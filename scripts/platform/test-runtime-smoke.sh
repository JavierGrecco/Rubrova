#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/../.." && pwd)"
PREPARE_SCRIPT="$SCRIPT_DIR/prepare-mycompany-6.2.sh"
DEPLOY_SCRIPT="$SCRIPT_DIR/deploy-mycompany-6.2.sh"

for command_name in docker curl shasum python3; do
  command -v "$command_name" >/dev/null 2>&1 || {
    echo "Falta el comando requerido: $command_name" >&2
    exit 2
  }
done
docker compose version >/dev/null

HOST_OS="$(uname -s)"
HOST_ARCH="$(uname -m)"
LOCAL_MAC_PREVIEW=false
if [[ "$HOST_OS" == "Linux" && "$HOST_ARCH" == "x86_64" ]]; then
  :
elif [[ "$HOST_OS" == "Darwin" && "$HOST_ARCH" == "x86_64" ]]; then
  LOCAL_MAC_PREVIEW=true
  echo "Ejecutando el runtime en Mac Intel x86_64."
elif [[ "$HOST_OS" == "Darwin" && "$HOST_ARCH" == "arm64" && "${RUBROVA_ALLOW_EXPERIMENTAL_MACOS_AMD64_EMULATION:-false}" == "true" ]]; then
  LOCAL_MAC_PREVIEW=true
  echo "AVISO: vista previa experimental en Apple Silicon: el runtime se ejecutará como linux/amd64 por emulación."
  echo "Esta modalidad sirve para probar la interfaz localmente; no certifica rendimiento ni compatibilidad de producción."
else
  echo "El smoke aceptado requiere Linux x86_64. Apple Silicon sólo puede usar la vista previa experimental con RUBROVA_ALLOW_EXPERIMENTAL_MACOS_AMD64_EMULATION=true." >&2
  exit 2
fi

WORK_PARENT="${RUBROVA_RUNTIME_WORK_DIR:-${TMPDIR:-/tmp}}"
mkdir -p "$WORK_PARENT"
WORK_DIR="$(mktemp -d "$WORK_PARENT/rubrova-runtime.XXXXXX")"
CACHE_DIR="${RUBROVA_CACHE_DIR:-$WORK_DIR/cache}"
COMPOSE_DIR="$WORK_DIR/mycompany-6.2"
PROJECT_NAME="${COMPOSE_PROJECT_NAME:-rubrova-smoke-${GITHUB_RUN_ID:-local}}"
INGRESS_NETWORK="$PROJECT_NAME"_ingress
RUNTIME_NETWORK="$PROJECT_NAME"_default
COMPOSE_FILE="$COMPOSE_DIR/compose.yaml"
EXTENSION_OVERRIDE_FILE="$COMPOSE_DIR/compose.rubrova.override.yaml"
IMAGE_OVERRIDE_FILE="$COMPOSE_DIR/compose.images.override.yaml"
LOCAL_PREVIEW_OVERRIDE_FILE="$COMPOSE_DIR/compose.local-preview.override.yaml"
WEB_URL="${RUBROVA_WEB_URL:-http://127.0.0.1:8080/login}"
STARTUP_TIMEOUT_SECONDS="${RUBROVA_STARTUP_TIMEOUT_SECONDS:-900}"
KEEP_RUNTIME_STACK="${RUBROVA_KEEP_RUNTIME_STACK:-false}"
KEEP_WORK_DIR="${RUBROVA_KEEP_RUNTIME_WORK_DIR:-false}"
if [[ "$KEEP_RUNTIME_STACK" == "true" ]]; then KEEP_WORK_DIR=true; fi
MOCK_PROVIDER_PORT="${RUBROVA_MOCK_PROVIDER_PORT:-18765}"
BUILD_ARTIFACTS_DIR="${RUBROVA_BUILD_ARTIFACTS_DIR:-$WORK_DIR/build-artifacts}"
RUBROVA_IMAGE_TAG="${RUBROVA_RUNTIME_IMAGE_TAG:-${GITHUB_SHA:-local}}"
RUBROVA_IMAGE_TAG="${RUBROVA_IMAGE_TAG:0:12}"
SERVER_IMAGE="rubrova/server:6.2-$RUBROVA_IMAGE_TAG"
LOGICS_IMAGE="rubrova/logics:6.2-$RUBROVA_IMAGE_TAG"
CLIENT_IMAGE="rubrova/client:6.2-$RUBROVA_IMAGE_TAG"
MOCK_PROVIDER_IMAGE="rubrova/mock-provider:6.2-$RUBROVA_IMAGE_TAG"

mkdir -p "$CACHE_DIR" "$COMPOSE_DIR"

if [[ "$LOCAL_MAC_PREVIEW" == "true" ]]; then
  cat > "$LOCAL_PREVIEW_OVERRIDE_FILE" <<'YAML'
services:
  db:
    platform: linux/amd64
    ports: !override []
  logics:
    platform: linux/amd64
  server:
    platform: linux/amd64
    ports: !override
      - "127.0.0.1:7652:7652"
  client:
    platform: linux/amd64
    ports: !override
      - "127.0.0.1:8080:8080"
YAML
fi

compose() {
  local compose_files=(-f "$COMPOSE_FILE" -f "$EXTENSION_OVERRIDE_FILE" -f "$IMAGE_OVERRIDE_FILE")
  if [[ -s "$LOCAL_PREVIEW_OVERRIDE_FILE" ]]; then
    compose_files+=(-f "$LOCAL_PREVIEW_OVERRIDE_FILE")
  fi
  COMPOSE_PROJECT_NAME="$PROJECT_NAME" docker compose "${compose_files[@]}" --project-directory "$COMPOSE_DIR" "$@"
}

show_client_tomcat_logs() {
  local client_container
  client_container="$(compose ps -a -q client 2>/dev/null | head -n 1)"
  [[ -n "$client_container" ]] || return 0
  docker exec "$client_container" sh -c '
    found=false
    for log_file in /usr/local/tomcat/logs/catalina.*.log /usr/local/tomcat/logs/localhost.*.log; do
      [ -f "$log_file" ] || continue
      echo "=== $log_file ==="
      tail -n 160 "$log_file"
      found=true
    done
    if [ "$found" != true ]; then
      echo "No se encontraron archivos catalina/localhost en /usr/local/tomcat/logs."
    fi
  ' >&2 || true
}


diagnose_client_web_connectivity() {
  local client_container client_ip
  client_container="$(compose ps -a -q client 2>/dev/null | head -n 1)"
  if [[ -z "$client_container" ]]; then
    echo "No hay contenedor cliente para inspeccionar." >&2
    return 0
  fi

  client_ip="$(docker inspect --format "{{with index .NetworkSettings.Networks \"$INGRESS_NETWORK\"}}{{.IPAddress}}{{end}}" "$client_container" 2>/dev/null || true)"
  echo "=== Diagnóstico de conectividad del cliente web ===" >&2
  docker inspect --format 'HostConfig.PortBindings={{json .HostConfig.PortBindings}} NetworkSettings.Ports={{json .NetworkSettings.Ports}} Networks={{json .NetworkSettings.Networks}}' "$client_container" >&2 || true
  docker port "$client_container" 8080/tcp >&2 || true

  echo "--- Socket TCP 8080 dentro del contenedor (puerto hexadecimal 1F90) ---" >&2
  docker exec "$client_container" sh -c '
    for socket_table in /proc/net/tcp /proc/net/tcp6; do
      [ -r "$socket_table" ] || continue
      awk '\''NR == 1 || (toupper($2) ~ /:1F90$/ && $4 == "0A") { print }'\'' "$socket_table"
    done
  ' >&2 || true

  if docker exec "$client_container" sh -c 'command -v jshell >/dev/null 2>&1'; then
    echo "--- HTTP desde dentro del contenedor (loopback e IP Docker) ---" >&2
    docker exec -i -e RUBROVA_CLIENT_IP="$client_ip" "$client_container" jshell --feedback concise <<'JAVA' >&2 || true
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
String ip = System.getenv("RUBROVA_CLIENT_IP");
String[] endpoints = new String[] {
    "http://127.0.0.1:8080/login",
    ip == null || ip.isBlank() ? "" : "http://" + ip + ":8080/login"
};
for (String endpoint : endpoints) {
    if (endpoint.isBlank()) continue;
    try {
        HttpURLConnection connection = (HttpURLConnection) new URL(endpoint).openConnection(Proxy.NO_PROXY);
        connection.setConnectTimeout(3000);
        connection.setReadTimeout(3000);
        connection.setInstanceFollowRedirects(false);
        System.out.println("CLIENT_INTERNAL_HTTP " + endpoint + " => " + connection.getResponseCode());
        connection.disconnect();
    } catch (Exception error) {
        System.out.println("CLIENT_INTERNAL_HTTP " + endpoint + " => " + error.getClass().getSimpleName() + ": " + error.getMessage());
    }
}
/exit
JAVA
  else
    echo "JShell no está disponible en la imagen cliente; se conserva el diagnóstico de sockets." >&2
  fi

  echo "--- Listener publicado en el host ---" >&2
  if command -v ss >/dev/null 2>&1; then
    ss -ltnp 2>/dev/null | grep -E '(:8080[[:space:]]|:8080$)' >&2 || true
  else
    echo "ss no está instalado en el host." >&2
  fi
  echo "--- Variables de proxy presentes en el runner (sólo nombres) ---" >&2
  env | cut -d= -f1 | grep -i 'proxy' >&2 || true
  echo "--- Prueba HTTP directa desde el host, sin proxy ---" >&2
  curl --verbose --noproxy '*' --silent --show-error --output /dev/null \
    --write-out 'HOST_HTTP_STATUS=%{http_code} CONNECT_SECONDS=%{time_connect} TOTAL_SECONDS=%{time_total}\n' \
    --connect-timeout 3 --max-time 8 "$WEB_URL" >&2 || true
}

cleanup() {
  local exit_code=$?
  trap - EXIT
  set +e
  if [[ -s "$COMPOSE_FILE" && -s "$EXTENSION_OVERRIDE_FILE" && -s "$IMAGE_OVERRIDE_FILE" ]]; then
    if [[ "$exit_code" -ne 0 ]]; then
      echo "=== Estado final de los contenedores ===" >&2
      compose ps --all >&2
      echo "=== Últimos registros de MyCompany ===" >&2
      compose logs --no-color --tail=180 >&2
      echo "=== Diagnóstico de conectividad del cliente web ===" >&2
      diagnose_client_web_connectivity
      echo "=== Logs internos de Tomcat (cliente web) ===" >&2
      show_client_tomcat_logs
    fi
    if [[ "$KEEP_RUNTIME_STACK" == "true" && "$exit_code" -eq 0 ]]; then
      echo ""
      echo "VISTA PREVIA RUBROVA ACTIVA: $WEB_URL"
      echo "Proyecto Docker: $PROJECT_NAME"
      echo "Datos sintéticos aislados en: $WORK_DIR"
      echo "La interfaz web y RMI se enlazan sólo a 127.0.0.1."
      stop_command="COMPOSE_PROJECT_NAME=$(printf '%q' "$PROJECT_NAME") docker compose -f $(printf '%q' "$COMPOSE_FILE") -f $(printf '%q' "$EXTENSION_OVERRIDE_FILE") -f $(printf '%q' "$IMAGE_OVERRIDE_FILE")"
      if [[ -s "$LOCAL_PREVIEW_OVERRIDE_FILE" ]]; then
        stop_command+=" -f $(printf '%q' "$LOCAL_PREVIEW_OVERRIDE_FILE")"
      fi
      stop_command+=" --project-directory $(printf '%q' "$COMPOSE_DIR") down --volumes --remove-orphans && rm -rf $(printf '%q' "$WORK_DIR")"
      echo "Para detener el sistema y borrar la base sintética, copiá y ejecutá:"
      echo "$stop_command"
    else
      compose down --volumes --remove-orphans
    fi
  fi
  if [[ "$KEEP_WORK_DIR" != "true" ]]; then
    cleanup_failed=0
    if ! rm -rf "$WORK_DIR" 2>/dev/null; then
      if command -v sudo >/dev/null 2>&1 && sudo -n rm -rf "$WORK_DIR"; then
        echo "Directorio temporal limpiado con permisos elevados (archivos creados por contenedores)."
      else
        echo "No se pudo eliminar por completo el directorio temporal: $WORK_DIR" >&2
        cleanup_failed=1
      fi
    fi
    if [[ "$exit_code" -eq 0 && "$cleanup_failed" -ne 0 ]]; then
      exit_code=1
    fi
  else
    echo "Directorio de diagnóstico conservado: $WORK_DIR"
  fi
  exit "$exit_code"
}
trap cleanup EXIT

echo "Preparando la prueba de aceptación sin salida a Internet."
echo "1/6 Preparando el Compose MyCompany 6.2; las imágenes de aplicación salen del fork Rubrova"
RUBROVA_CACHE_DIR="$CACHE_DIR" bash "$PREPARE_SCRIPT"
cp "$CACHE_DIR/compose.yaml" "$COMPOSE_FILE"

echo "2/7 Preparando la extensión Rubrova y su override Docker compartido"
bash "$DEPLOY_SCRIPT" docker "$COMPOSE_DIR"
SETTINGS_FILE="$COMPOSE_DIR/docker-server/settings.properties"
[[ -s "$EXTENSION_OVERRIDE_FILE" ]] || {
  echo "No se preparó compose.rubrova.override.yaml." >&2
  exit 1
}
echo "2.1/7 Construyendo imágenes propias desde los artefactos compilados del SHA actual"
if [[ "${RUBROVA_BUILD_ARTIFACTS_DIR:-}" == "" ]]; then
  mkdir -p "$BUILD_ARTIFACTS_DIR"
  cp "$REPO_ROOT/vendor/platform/server/target/lsfusion-server-6.2.jar" "$BUILD_ARTIFACTS_DIR/server.jar"
  cp "$REPO_ROOT/vendor/mycompany/target/lsfusion-server-6.2.jar" "$BUILD_ARTIFACTS_DIR/logics.jar"
  cp "$REPO_ROOT/vendor/platform/web-client/target/lsfusion-client-6.2.war" "$BUILD_ARTIFACTS_DIR/client.war"
fi
bash "$SCRIPT_DIR/build-rubrova-runtime-images.sh" "$BUILD_ARTIFACTS_DIR" "$RUBROVA_IMAGE_TAG"

MOCK_PROVIDER_BUILD_DIR="$WORK_DIR/mock-provider-build"
mkdir -p "$MOCK_PROVIDER_BUILD_DIR"
cp "$SCRIPT_DIR/mock-integration-provider.py" "$MOCK_PROVIDER_BUILD_DIR/mock-integration-provider.py"
cat > "$MOCK_PROVIDER_BUILD_DIR/Dockerfile" <<'DOCKERFILE'
FROM python:3.13-alpine
WORKDIR /app
COPY mock-integration-provider.py /app/mock-integration-provider.py
EXPOSE 18765
CMD ["python3", "/app/mock-integration-provider.py", "--host", "0.0.0.0", "--port", "18765"]
DOCKERFILE
echo "Construyendo simulador HTTP local: $MOCK_PROVIDER_IMAGE"
docker build --platform linux/amd64 --tag "$MOCK_PROVIDER_IMAGE" "$MOCK_PROVIDER_BUILD_DIR"

cat > "$IMAGE_OVERRIDE_FILE" <<YAML
services:
  logics:
    image: $LOGICS_IMAGE
    platform: linux/amd64
    pull_policy: never
  server:
    depends_on:
      db:
        condition: service_healthy
      logics:
        condition: service_completed_successfully
      mock-provider:
        condition: service_started
    image: $SERVER_IMAGE
    platform: linux/amd64
    pull_policy: never
    healthcheck:
      test: ["CMD-SHELL", "grep -iqE ':1DE4[[:space:]]+[[:xdigit:]]+:[[:xdigit:]]+[[:space:]]+0A' /proc/net/tcp /proc/net/tcp6"]
      interval: 2s
      timeout: 3s
      retries: 90
      start_period: 30s
  client:
    depends_on:
      server:
        condition: service_healthy
    image: $CLIENT_IMAGE
    platform: linux/amd64
    networks:
      - default
      - ingress
    # Publish through the non-internal ingress bridge, bound only to loopback.
    ports: !override
      - "127.0.0.1:8080:8080"
    pull_policy: never
  db:
    image: postgres:18@sha256:eb63372c1e05c755f55fa30cbd07aecc443676fc6c0fa90b9002d01537841e1a
    volumes:
      - ./docker-db-pg18:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d postgres"]
      interval: 2s
      timeout: 3s
      retries: 30
      start_period: 5s
  # El simulador HTTP se comunica directamente con el servidor dentro de la red privada.
  mock-provider:
    image: $MOCK_PROVIDER_IMAGE
    platform: linux/amd64
    pull_policy: never
networks:
  # Database, logic and application communication stays on an isolated network.
  default:
    internal: true
  # Tomcat needs a bridge with host-facing port publication. Disable outbound NAT
  # and verify egress from the client container before accepting this topology.
  ingress:
    driver: bridge
    driver_opts:
      com.docker.network.bridge.host_binding_ipv4: "127.0.0.1"
      com.docker.network.bridge.enable_ip_masquerade: "false"
YAML

grep -qx 'logics.topModule = RubrovaCustom' "$SETTINGS_FILE" || {
  echo "No se configuró el punto de entrada RubrovaCustom." >&2
  exit 1
}
echo "Preparando tipo de precio minorista con moneda ARS en un módulo de prueba aislado."
cat > "$COMPOSE_DIR/docker-server/RubrovaCISalesFixture.lsf" <<'LSF'
MODULE RubrovaCISalesFixture;
REQUIRE MyCompany, RubrovaPOSLocalization;
NAMESPACE Sales;

// El POS convierte el precio de lista usando la moneda de la organización.
loadDefaultData () + {
    currency(priceType('retail')) <- MasterData.defaultCurrency();
    priceType(Invoicing.invoiceType('retail')) <- priceType('retail');
    Invoicing.currency(Invoicing.invoiceType('retail')) <- MasterData.defaultCurrency();
}

// Identidades y stock sintéticos del depósito de CI.
rubrovaCITestLocation() = GROUP MAX Inventory.Location l
    IF Inventory.id(l) = 'rubrova-ci-location';
rubrovaCITestProduct() = GROUP MAX MasterData.Product p
    IF MasterData.id(p) = 'rubrova-ci-product';
rubrovaCITestStockSeeded = DATA BOOLEAN ();

loadDefaultData () + {
    IF NOT rubrovaCITestLocation() THEN
        NEW locationCI = Inventory.Location {
            Inventory.id(locationCI) <- 'rubrova-ci-location';
            Inventory.name(locationCI) <- 'Depósito de prueba Rubrova';
            Inventory.company(locationCI) <- MasterData.defaultCompany();
        }

    Inventory.positiveOnHand(rubrovaCITestLocation()) <- TRUE;

    IF NOT rubrovaCITestStockSeeded() THEN {
        NEW adjustmentCI = Inventory.Adjustment {
            Inventory.type(adjustmentCI) <- Inventory.AdjustmentType.all;
            Inventory.location(adjustmentCI) <- rubrovaCITestLocation();
            Inventory.inProgress(adjustmentCI) <- TRUE;

            NEW adjustmentLineCI = Inventory.AdjustmentLine {
                Inventory.adjustment(adjustmentLineCI) <- adjustmentCI;
                Inventory.product(adjustmentLineCI) <- rubrovaCITestProduct();
                Inventory.location(adjustmentLineCI) <- rubrovaCITestLocation();
                Inventory.realQuantity(adjustmentLineCI) <- 10;
            }

            Inventory.done(adjustmentCI) <- TRUE;
        }
        rubrovaCITestStockSeeded() <- TRUE;
    }

    // MyCompany ya incorpora SessionShipment: sólo enlazamos la caja al depósito CI.
    Retail.location(Retail.pos('rubrova-ci')) <- rubrovaCITestLocation();
}

rubrovaTestInventoryApi () {
    EXPORT JSON FROM
        incomingQuantity = Inventory.inQuantity(rubrovaCITestLocation(), rubrovaCITestProduct()),
        outgoingQuantity = Inventory.outQuantity(rubrovaCITestLocation(), rubrovaCITestProduct()),
        onHand = Inventory.onHand(rubrovaCITestLocation(), rubrovaCITestProduct());
} @@api;

// Mantener en Docker el mismo contrato de protección contra sobredevolución
// que se prueba con la fixture nativa de CI.
rubrovaReturnSafetyApi () {
    EXPORT JSON FROM
        retailReturnQuantityGuardEnabled = Invoicing.checkReturnedQuantity(Invoicing.invoiceType('retail'));
} @@api;

rubrovaCISaleCount() = GROUP SUM 1
    IF Retail.session(Invoicing.Invoice i)
       AND Retail.pos(Retail.session(i)) = Retail.pos('rubrova-ci')
       AND Invoicing.countProductLines(i) > 0;

rubrovaCIPaidSaleCount() = GROUP SUM 1
    IF Retail.session(Invoicing.Invoice i)
       AND Retail.pos(Retail.session(i)) = Retail.pos('rubrova-ci')
       AND Invoicing.countProductLines(i) > 0 AND Invoicing.done(i);

rubrovaCISalesAmount() = GROUP SUM Invoicing.amount(Invoicing.Invoice i)
    IF Retail.session(i) AND Retail.pos(Retail.session(i)) = Retail.pos('rubrova-ci')
       AND Invoicing.countProductLines(i) > 0;

rubrovaCIPaidAmount() = GROUP SUM Invoicing.paid(Invoicing.Invoice i)
    IF Retail.session(i) AND Retail.pos(Retail.session(i)) = Retail.pos('rubrova-ci')
       AND Invoicing.countProductLines(i) > 0;

rubrovaCICashPaymentAmount() = GROUP SUM Retail.paid(Invoicing.Invoice i, Retail.cashPaymentMethod())
    IF Retail.session(i) AND Retail.pos(Retail.session(i)) = Retail.pos('rubrova-ci')
       AND Invoicing.countProductLines(i) > 0;

rubrovaCIIncomingPaymentCount() = GROUP SUM Invoicing.countIncomingPayment(Invoicing.Invoice i)
    IF Retail.session(i) AND Retail.pos(Retail.session(i)) = Retail.pos('rubrova-ci')
       AND Invoicing.countProductLines(i) > 0;

rubrovaTestSalesReconciliationApi () {
    EXPORT JSON FROM
        salesCount = rubrovaCISaleCount(),
        paidSalesCount = rubrovaCIPaidSaleCount(),
        invoiceAmount = rubrovaCISalesAmount(),
        paidAmount = rubrovaCIPaidAmount(),
        cashPaidAmount = rubrovaCICashPaymentAmount(),
        incomingPaymentCount = rubrovaCIIncomingPaymentCount(),
        sessionCashPaid = Retail.paid(Retail.openedSession(Retail.pos('rubrova-ci')), Retail.cashPaymentMethod()),
        cashBalance = Retail.cashBalance(Retail.pos('rubrova-ci'));
} @@api;

rubrovaCITestSession() = GROUP MAX Retail.Session s
    IF Retail.pos(s) = Retail.pos('rubrova-ci');

rubrovaTestSessionCloseApi () {
    EXPORT JSON FROM
        sessionNumber = Retail.number(rubrovaCITestSession()),
        openingDateTime = Retail.openingDateTime(rubrovaCITestSession()),
        closingDateTime = Retail.closingDateTime(rubrovaCITestSession()),
        sessionStatus = CASE WHEN Retail.opened(rubrovaCITestSession()) THEN 'OPEN' ELSE 'CLOSED',
        salesCount = Retail.countInvoices(rubrovaCITestSession()),
        salesAmount = Retail.totalAmountInvoice(rubrovaCITestSession()),
        returnsCount = Retail.countBills(rubrovaCITestSession()),
        returnsAmount = Retail.totalAmountBill(rubrovaCITestSession()),
        netAmount = Retail.amount(rubrovaCITestSession()),
        cashPaid = Retail.paid(rubrovaCITestSession(), Retail.cashPaymentMethod()),
        cashBalance = Retail.cashBalance(Retail.pos('rubrova-ci'));
} @@api;
LSF

# La fixture de abastecimiento contiene sondas necesarias para el diagnóstico
# de cancelación de recepción. Sólo se copia al runtime efímero de CI.
cp "$SCRIPT_DIR/fixtures/RubrovaCIReplenishmentFixture.lsf" \
  "$COMPOSE_DIR/docker-server/RubrovaCIReplenishmentFixture.lsf"

ENTRYPOINT_FILE="$COMPOSE_DIR/docker-server/RubrovaCustom.lsf"
python3 - "$ENTRYPOINT_FILE" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
source = path.read_text(encoding="utf-8")
old = "REQUIRE MyCompany, RubrovaPOSLocalization, RubrovaIntegrationResilience, RubrovaPaymentTerminals, RubrovaReplenishmentExport, RubrovaRetailReturns, RubrovaRetailRefundLimits;"
new = "REQUIRE MyCompany, RubrovaPOSLocalization, RubrovaIntegrationResilience, RubrovaPaymentTerminals, RubrovaReplenishmentExport, RubrovaRetailReturns, RubrovaCISalesFixture, RubrovaCIReplenishmentFixture;"
if source.count(old) != 1:
    raise SystemExit("No se encontró una única lista de REQUIRE esperada en RubrovaCustom.lsf.")
path.write_text(source.replace(old, new, 1), encoding="utf-8")
PY

for module_file in RubrovaCustom.lsf RubrovaPOSLocalization.lsf RubrovaIntegrationResilience.lsf RubrovaPaymentTerminals.lsf RubrovaReplenishmentExport.lsf RubrovaRetailReturns.lsf RubrovaRetailRefundLimits.lsf RubrovaRetailCashExpenses.lsf RubrovaCISalesFixture.lsf RubrovaCIReplenishmentFixture.lsf MyCompanyResourceBundle_es_AR.properties; do
  [[ -s "$COMPOSE_DIR/docker-server/$module_file" ]] || {
    echo "No se preparó el archivo de extensión: $module_file" >&2
    exit 1
  }
done

echo "Preparando un puesto de caja y cuentas de prueba sólo en la copia efímera de CI."
cat >> "$COMPOSE_DIR/docker-server/RubrovaPOSLocalization.lsf" <<'LSF'

// Datos descartables para la aceptación visual del POS en CI.
// Este bloque se agrega sólo al archivo temporal de docker-server; no está en el despliegue.
loadDefaultData () + {
    IF NOT defaultCurrency() THEN
        NEW currencyCI = Currency {
            id(currencyCI) <- 'ARS';
            name(currencyCI) <- 'Peso argentino';
            defaultCurrency() <- currencyCI;
        }

    IF NOT pos('rubrova-ci') THEN {
        NEW centralAccountCI = CashAccount {
            name(centralAccountCI) <- 'Cuenta central CI';
            holder(centralAccountCI) <- defaultCompany();
            currency(centralAccountCI) <- defaultCurrency();

            NEW cashAccountCI = CashAccount {
                name(cashAccountCI) <- 'Efectivo CI';
                holder(cashAccountCI) <- defaultCompany();
                currency(cashAccountCI) <- defaultCurrency();

                NEW cardAccountCI = CashAccount {
                    name(cardAccountCI) <- 'Tarjeta CI';
                    holder(cardAccountCI) <- defaultCompany();
                    currency(cardAccountCI) <- defaultCurrency();

                    NEW cashRegisterCI = Pos {
                        id(cashRegisterCI) <- 'rubrova-ci';
                        name(cashRegisterCI) <- 'Caja de prueba Rubrova';
                        company(cashRegisterCI) <- defaultCompany();
                        // MyCompany exige un tipo de comprobante para habilitar el puesto POS.
                        invoiceType(cashRegisterCI) <- invoiceType('retail');
                        account(cashRegisterCI) <- centralAccountCI;
                        account(cashRegisterCI, PaymentMethod pm) <- cashAccountCI WHERE pm = cashPaymentMethod();
                        account(cashRegisterCI, PaymentMethod pm) <- cardAccountCI WHERE id(pm) = 'card';
                    }
                }
            }
        }
    }

    // Producto unitario y código de barras sintéticos para la siguiente prueba del circuito de venta.
    IF NOT uom('1') THEN
        NEW unitCI = Uom {
            id(unitCI) <- '1';
            name(unitCI) <- 'Unidad';
        }

    IF NOT rootCategory() THEN
        NEW rootCategoryCI = Category {
            id(rootCategoryCI) <- 'rubrova-ci-root';
            name(rootCategoryCI) <- 'Productos de prueba Rubrova';
        }

    IF NOT item('rubrova-ci-product') THEN
        NEW productCI = Product {
            id(productCI) <- 'rubrova-ci-product';
            dataName(productCI) <- 'Producto de prueba Rubrova';
            category(productCI) <- rootCategory();
            uom(productCI) <- uom('1');
            salesPrice(productCI) <- 1250;
        }

    // loadDefaultData se ejecuta en el servidor; inicializar ambos filtros del catálogo POS.
    canBeSold(item('rubrova-ci-product')) <- TRUE;
    archived(item('rubrova-ci-product')) <- NULL;

    IF NOT itemBarCode('7790000000013') THEN
        NEW barcodeCI = BarCode {
            id(barcodeCI) <- '7790000000013';
            item(barcodeCI) <- item('rubrova-ci-product');
        }
}
LSF
grep -q "rubrova-ci" "$COMPOSE_DIR/docker-server/RubrovaPOSLocalization.lsf" || {
  echo "No se agregó el puesto POS efímero para CI." >&2
  exit 1
}

MOCK_PROVIDER_URL="http://mock-provider:$MOCK_PROVIDER_PORT"
cat >> "$COMPOSE_DIR/docker-server/RubrovaIntegrationResilience.lsf" <<LSF

// Endpoints exclusivos de la base efímera CI: nunca se instalan en Rubrova.
rubrovaTestHttpTimeout () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de timeout', 'ci-timeout-001',
        '$MOCK_PROVIDER_URL/slow?delay=5', 1000);
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'unexpected-success' ELSE 'failure-captured',
        category = rubrovaHttpFailureCategory(),
        retryable = rubrovaHttpCanRetry(),
        retryAfter = rubrovaHttpRetryAfter(),
        httpStatus = statusHttp(),
        userMessage = rubrovaHttpFailureMessage();
} @@api;

rubrovaHttp408IncidentCount() = GROUP SUM 1
    IF correlationId(IntegrationIncident i) = 'ci-http-408-001';

rubrovaHttp408RetryableIncidentCount() = GROUP SUM 1
    IF correlationId(IntegrationIncident i) = 'ci-http-408-001' AND safeToRetry(i);

rubrovaTestHttpTransientStatus () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de respuesta transitoria 408', 'ci-http-408-001',
        '$MOCK_PROVIDER_URL/status/408', 4000);
    // EXPORT JSON debe exponer un escalar: se cuenta el valor BOOLEAN persistido.
    // Antes del cambio, incidentRetryable = safeToRetry(IntegrationIncident i) no agregaba las filas.
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'unexpected-success' ELSE 'captured',
        category = rubrovaHttpFailureCategory(),
        retryable = rubrovaHttpCanRetry(),
        httpStatus = statusHttp(),
        incidentCount = rubrovaHttp408IncidentCount(),
        incidentRetryable = rubrovaHttp408RetryableIncidentCount() = 1;
} @@api;

rubrovaHttp429RetryAfterIncidentCount() = GROUP SUM 1
    IF correlationId(IntegrationIncident i) = 'ci-rate-limit-001' AND retryAfterHeader(i) = '2';

rubrovaTestHttpRateLimit () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de límite de solicitudes', 'ci-rate-limit-001',
        '$MOCK_PROVIDER_URL/status/429', 4000);
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'unexpected-success' ELSE 'captured',
        category = rubrovaHttpFailureCategory(),
        retryable = rubrovaHttpCanRetry(),
        retryAfter = rubrovaHttpRetryAfter(),
        incidentRetryAfterPersisted = rubrovaHttp429RetryAfterIncidentCount() = 1,
        httpStatus = statusHttp(),
        userMessage = rubrovaHttpFailureMessage();
} @@api;

rubrovaTestHttpServerError () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de error 503', 'ci-server-error-001',
        '$MOCK_PROVIDER_URL/status/503', 4000);
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'unexpected-success' ELSE 'captured',
        category = rubrovaHttpFailureCategory(),
        retryable = rubrovaHttpCanRetry(),
        httpStatus = statusHttp(),
        userMessage = rubrovaHttpFailureMessage();
} @@api;

rubrovaTestHttp400 () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de error HTTP 400', 'ci-http-400-001',
        '$MOCK_PROVIDER_URL/status/400', 4000);
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'unexpected-success' ELSE 'captured',
        category = rubrovaHttpFailureCategory(),
        retryable = rubrovaHttpCanRetry(),
        httpStatus = statusHttp(),
        userMessage = rubrovaHttpFailureMessage();
} @@api;

rubrovaTestHttp401 () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de error HTTP 401', 'ci-http-401-001',
        '$MOCK_PROVIDER_URL/status/401', 4000);
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'unexpected-success' ELSE 'captured',
        category = rubrovaHttpFailureCategory(),
        retryable = rubrovaHttpCanRetry(),
        httpStatus = statusHttp(),
        userMessage = rubrovaHttpFailureMessage();
} @@api;

rubrovaTestHttp403 () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de error HTTP 403', 'ci-http-403-001',
        '$MOCK_PROVIDER_URL/status/403', 4000);
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'unexpected-success' ELSE 'captured',
        category = rubrovaHttpFailureCategory(),
        retryable = rubrovaHttpCanRetry(),
        httpStatus = statusHttp(),
        userMessage = rubrovaHttpFailureMessage();
} @@api;

rubrovaTestHttp409 () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de error HTTP 409', 'ci-http-409-001',
        '$MOCK_PROVIDER_URL/status/409', 4000);
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'unexpected-success' ELSE 'captured',
        category = rubrovaHttpFailureCategory(),
        retryable = rubrovaHttpCanRetry(),
        httpStatus = statusHttp(),
        userMessage = rubrovaHttpFailureMessage();
} @@api;

rubrovaTestHttpRecovery () {
    rubrovaHttpGet('Rubrova Mock Provider', 'Prueba de recuperación', 'ci-recovery-001',
        '$MOCK_PROVIDER_URL/ok', 4000);
    EXPORT JSON FROM
        outcome = IF rubrovaHttpSucceeded() THEN 'success' ELSE 'failure',
        category = rubrovaHttpFailureCategory();
} @@api;

rubrovaMockIncidentCount () = GROUP SUM 1
    IF provider(IntegrationIncident i) = 'Rubrova Mock Provider';

rubrovaTestIncidentCountApi () {
    EXPORT JSON FROM incidentCount = rubrovaMockIncidentCount();
} @@api;

rubrovaTestPosConfigurationApi () {
    EXPORT JSON FROM
        defaultCurrencyName = name(defaultCurrency()),
        retailInvoiceCurrencyName = Invoicing.nameCurrency(Invoicing.invoiceType('retail')),
        retailInvoicePriceTypeName = Sales.namePriceType(Invoicing.invoiceType('retail')),
        retailPriceTypeCurrencyName = Sales.nameCurrency(Sales.priceType('retail')),
        cashMethodName = name(Retail.cashPaymentMethod()),
        centralCashAccountName = Retail.nameAccount(Retail.pos('rubrova-ci')),
        cardMethodName = name(Retail.paymentMethod('card')),
        cashAccountName = Retail.nameAccount(Retail.pos('rubrova-ci'), Retail.cashPaymentMethod()),
        cardAccountName = Retail.nameAccount(Retail.pos('rubrova-ci'), Retail.paymentMethod('card')),
        cashDisabled = Retail.disabled(Retail.pos('rubrova-ci'), Retail.cashPaymentMethod()),
        cardDisabled = Retail.disabled(Retail.pos('rubrova-ci'), Retail.paymentMethod('card')),
        openSessionNumber = Retail.number(Retail.openedSession(Retail.pos('rubrova-ci')));
} @@api;
LSF

echo "3/6 Validando que Compose use sólo las imágenes de aplicación construidas por Rubrova"
compose config --quiet
COMPOSE_IMAGES="$(compose config --images)"
for expected_image in "$LOGICS_IMAGE" "$SERVER_IMAGE" "$CLIENT_IMAGE"; do
  grep -Fxq "$expected_image" <<< "$COMPOSE_IMAGES" || {
    echo "Compose no quedó configurado con la imagen Rubrova esperada: $expected_image" >&2
    printf '%s\n' "$COMPOSE_IMAGES" >&2
    exit 1
  }
done
if grep -Eq '^lsfusion/(mycompany|server|client):' <<< "$COMPOSE_IMAGES"; then
  echo "El runtime conserva una imagen oficial de aplicación; no se acepta como build propio." >&2
  printf '%s\n' "$COMPOSE_IMAGES" >&2
  exit 1
fi
SERVICES="$(compose config --services)"
SERVICE_COUNT="$(printf '%s\n' "$SERVICES" | awk 'NF { count++ } END { print count+0 }')"
if [[ "$SERVICE_COUNT" -lt 4 ]]; then
  echo "Se esperaban al menos cuatro servicios en el Compose oficial; se encontraron $SERVICE_COUNT." >&2
  printf '%s\n' "$SERVICES" >&2
  exit 1
fi
printf 'Servicios definidos (%s):\n%s\n' "$SERVICE_COUNT" "$SERVICES"

echo "4/7 Iniciando MyCompany 6.2 en un proyecto efímero"
compose up -d --remove-orphans

echo "4/7 Verificando que Tomcat sólo publique el cliente web en loopback"
CLIENT_CONTAINER_ID="$(compose ps -a -q client | head -n 1)"
[[ -n "$CLIENT_CONTAINER_ID" ]] || {
  echo "No se encontró el contenedor del cliente web." >&2
  exit 1
}
CLIENT_HOST_BINDINGS_JSON="$(docker inspect --format '{{json (index .HostConfig.PortBindings "8080/tcp")}}' "$CLIENT_CONTAINER_ID")"
python3 - "$CLIENT_HOST_BINDINGS_JSON" <<'PY'
import json
import sys

try:
    bindings = json.loads(sys.argv[1])
except (TypeError, ValueError) as error:
    raise SystemExit(f"No se pudo interpretar el binding de Tomcat: {error}")

actual = {
    (str(binding.get("HostIp") or ""), str(binding.get("HostPort") or ""))
    for binding in bindings or []
}
expected = {("127.0.0.1", "8080")}
if actual != expected:
    raise SystemExit(
        "El cliente web debe tener sólo el binding 127.0.0.1:8080; "
        f"bindings recibidos: {sorted(actual)!r}"
    )
PY
echo "RUBROVA_CLIENT_LOOPBACK_BINDING=127.0.0.1:8080"
EFFECTIVE_CLIENT_PORT="$(docker port "$CLIENT_CONTAINER_ID" 8080/tcp 2>/dev/null | tr -d '\r' | sort -u)"
if [[ "$EFFECTIVE_CLIENT_PORT" != "127.0.0.1:8080" ]]; then
  echo "Docker no activó la publicación efectiva del cliente en 127.0.0.1:8080." >&2
  printf 'Docker port reportó: %s\n' "$EFFECTIVE_CLIENT_PORT" >&2
  exit 1
fi
echo "RUBROVA_CLIENT_PUBLISHED_PORT=127.0.0.1:8080"

echo "4.0/7 Verificando redes privada e ingress sin NAT de salida."
RUNTIME_NETWORK="$PROJECT_NAME"_default
INGRESS_NETWORK="$PROJECT_NAME"_ingress
SERVER_CONTAINER_ID="$(compose ps -a -q server | head -n 1)"
[[ -n "$SERVER_CONTAINER_ID" ]] || {
  echo "No se encontró el contenedor server para comprobar el aislamiento de red." >&2
  exit 1
}
[[ "$(docker network inspect --format '{{.Internal}}' "$RUNTIME_NETWORK")" == "true" ]] || {
  echo "La red privada del runtime debe permanecer internal=true." >&2
  exit 1
}
[[ "$(docker network inspect --format '{{.Internal}}' "$INGRESS_NETWORK")" == "false" ]] || {
  echo "La red ingress debe ser una bridge normal para publicar el puerto web." >&2
  exit 1
}
[[ "$(docker network inspect --format '{{.Driver}}' "$INGRESS_NETWORK")" == "bridge" ]] || {
  echo "La red ingress no usa el driver bridge esperado." >&2
  exit 1
}
INGRESS_MASQUERADE="$(docker network inspect --format '{{index .Options "com.docker.network.bridge.enable_ip_masquerade"}}' "$INGRESS_NETWORK")"
INGRESS_HOST_BINDING="$(docker network inspect --format '{{index .Options "com.docker.network.bridge.host_binding_ipv4"}}' "$INGRESS_NETWORK")"
[[ "$INGRESS_MASQUERADE" == "false" && "$INGRESS_HOST_BINDING" == "127.0.0.1" ]] || {
  echo "La red ingress debe deshabilitar NAT de salida y enlazar publicaciones al loopback." >&2
  printf 'enable_ip_masquerade=%s host_binding_ipv4=%s\n' "$INGRESS_MASQUERADE" "$INGRESS_HOST_BINDING" >&2
  exit 1
}

for service_name in db logics server mock-provider; do
  service_container="$(compose ps -a -q "$service_name" | head -n 1)"
  [[ -n "$service_container" ]] || {
    echo "Falta el contenedor del servicio $service_name en la prueba offline." >&2
    exit 1
  }
  service_networks="$(docker inspect --format '{{range $name, $config := .NetworkSettings.Networks}}{{println $name}}{{end}}' "$service_container")"
  service_network_count="$(docker inspect --format '{{len .NetworkSettings.Networks}}' "$service_container")"
  if [[ "$service_network_count" != "1" ]] || ! grep -Fxq "$RUNTIME_NETWORK" <<< "$service_networks"; then
    echo "El servicio $service_name debe permanecer exclusivamente en la red privada $RUNTIME_NETWORK." >&2
    printf '%s\n' "$service_networks" >&2
    exit 1
  fi
done

CLIENT_NETWORKS="$(docker inspect --format '{{range $name, $config := .NetworkSettings.Networks}}{{println $name}}{{end}}' "$CLIENT_CONTAINER_ID")"
CLIENT_NETWORK_COUNT="$(docker inspect --format '{{len .NetworkSettings.Networks}}' "$CLIENT_CONTAINER_ID")"
if [[ "$CLIENT_NETWORK_COUNT" != "2" ]] || ! grep -Fxq "$RUNTIME_NETWORK" <<< "$CLIENT_NETWORKS" || ! grep -Fxq "$INGRESS_NETWORK" <<< "$CLIENT_NETWORKS"; then
  echo "El cliente debe conectar a la red privada y a la red ingress, sin redes adicionales." >&2
  printf '%s\n' "$CLIENT_NETWORKS" >&2
  exit 1
fi

echo "Comprobando que el cliente no pueda abrir conexiones TCP hacia Internet."
EGRESS_PROBE_OUTPUT="$(docker exec -i "$CLIENT_CONTAINER_ID" jshell --feedback concise 2>&1 <<'JAVA' || true
import java.net.*;
boolean reachable = false;
try (Socket socket = new Socket()) {
    socket.connect(new InetSocketAddress("1.1.1.1", 443), 2500);
    reachable = true;
} catch (Exception ignored) {
}
System.out.println("RUBROVA_CLIENT_EXTERNAL_EGRESS=" + (reachable ? "reachable" : "blocked"));
if (reachable) System.exit(23);
/exit
JAVA
)"
if ! grep -Fq "RUBROVA_CLIENT_EXTERNAL_EGRESS=blocked" <<< "$EGRESS_PROBE_OUTPUT"; then
  echo "El cliente web conserva salida TCP hacia un destino público; no se acepta como prueba offline." >&2
  printf '%s\n' "$EGRESS_PROBE_OUTPUT" >&2
  exit 1
fi

printf 'RUBROVA_RUNTIME_NETWORK=%s\n' "$RUNTIME_NETWORK"
printf 'RUBROVA_INGRESS_NETWORK=%s\n' "$INGRESS_NETWORK"
echo "RUBROVA_RUNTIME_NETWORK_INTERNAL=true"
echo "RUBROVA_INGRESS_EGRESS_MASQUERADE=false"
echo "RUBROVA_RUNTIME_EXTERNAL_EGRESS=blocked"
echo "PostgreSQL, lógica, servidor y simulador siguen sólo en la red privada; Tomcat publica en loopback por ingress sin NAT de salida."

echo "4.0.1/7 Comprobando la ubicación y persistencia de PostgreSQL 18"
DB_CONTAINER_ID="$(compose ps -q db)"
[[ -n "$DB_CONTAINER_ID" ]] || { echo "No se encontró el contenedor PostgreSQL." >&2; exit 1; }
DB_PGDATA="$(compose exec -T db sh -c 'printf "%s" "$PGDATA"' | tr -d "\r")"
[[ "$DB_PGDATA" == "/var/lib/postgresql/18/docker" ]] || {
  echo "PostgreSQL 18 usa un PGDATA inesperado: $DB_PGDATA" >&2
  exit 1
}
DB_MOUNTS="$(docker inspect --format '{{range .Mounts}}{{println .Source "->" .Destination}}{{end}}' "$DB_CONTAINER_ID")"
printf 'Montajes de PostgreSQL:\n%s\n' "$DB_MOUNTS"
grep -Fq 'docker-db-pg18 -> /var/lib/postgresql' <<< "$DB_MOUNTS" || {
  echo "PostgreSQL no está usando el bind mount persistente docker-db-pg18 en /var/lib/postgresql." >&2
  exit 1
}
compose exec -T db sh -c 'test -s "$PGDATA/PG_VERSION"' || {
  echo "PostgreSQL no creó PG_VERSION dentro del PGDATA persistente." >&2
  exit 1
}
echo "PostgreSQL 18 verificado: PGDATA y bind mount persistente correctos."

echo "4.1/7 El servidor usa directamente mock-provider:$MOCK_PROVIDER_PORT dentro de la red interna."
echo "5/7 Comprobando que la configuración y los módulos Rubrova estén montados en el servidor"
SERVER_CONTAINER_ID="$(compose ps -q server)"
[[ -n "$SERVER_CONTAINER_ID" ]] || {
  echo "No se encontró el contenedor del servicio server." >&2
  exit 1
}
SERVER_ENV="$(docker inspect --format '{{range .Config.Env}}{{println .}}{{end}}' "$SERVER_CONTAINER_ID")"
for expected_env in "JAVA_OPTS=-Dlogics.topModule=RubrovaCustom" "USER_SETLANGUAGE=es" "USER_SETCOUNTRY=AR"; do
  if ! grep -Fxq "$expected_env" <<< "$SERVER_ENV"; then
    echo "El contenedor server no recibió el parámetro esperado: $expected_env" >&2
    exit 1
  fi
done
echo "Configuración de inicio verificada: RubrovaCustom + español (Argentina)."
SERVER_MOUNTS="$(docker inspect --format '{{range .Mounts}}{{println .Source "->" .Destination}}{{end}}' "$SERVER_CONTAINER_ID")"
printf 'Montajes del servidor:\n%s\n' "$SERVER_MOUNTS"
SERVER_MOUNT_DESTINATION="$(docker inspect "$SERVER_CONTAINER_ID" | python3 -c '
import json, os, sys
expected = os.path.realpath(sys.argv[1])
container = json.load(sys.stdin)[0]
matches = [
    mount["Destination"]
    for mount in container.get("Mounts", [])
    if os.path.realpath(mount.get("Source", "")) == expected
]
if len(matches) != 1:
    print("No se encontró un único montaje docker-server dentro del contenedor.", file=sys.stderr)
    sys.exit(2)
print(matches[0])
' "$COMPOSE_DIR/docker-server")"
echo "docker-server está montado en: $SERVER_MOUNT_DESTINATION"
docker exec "$SERVER_CONTAINER_ID" sh -ec '
  mount_dir="$1"
  for module_file in RubrovaCustom.lsf RubrovaPOSLocalization.lsf RubrovaIntegrationResilience.lsf RubrovaCISalesFixture.lsf RubrovaCIReplenishmentFixture.lsf MyCompanyResourceBundle_es_AR.properties; do
    test -s "$mount_dir/$module_file" || {
      echo "El contenedor server no ve $module_file en $mount_dir" >&2
      exit 1
    }
  done
  grep -qx "logics.topModule = RubrovaCustom" "$mount_dir/settings.properties" || {
    echo "El contenedor server no ve logics.topModule=RubrovaCustom en settings.properties" >&2
    exit 1
  }
  grep -qx "user.setLanguage = es" "$mount_dir/settings.properties" || {
    echo "El contenedor server no ve user.setLanguage=es en settings.properties" >&2
    exit 1
  }
  grep -qx "user.setCountry = AR" "$mount_dir/settings.properties" || {
    echo "El contenedor server no ve user.setCountry=AR en settings.properties" >&2
    exit 1
  }
  echo "Configuración activa visible en el contenedor:"
  grep -E "^[[:space:]]*(logics\\.(topModule|includePaths|excludePaths)|user\\.set(Language|Country))[[:space:]]*=" "$mount_dir/settings.properties" || true
' sh "$SERVER_MOUNT_DESTINATION"

echo "Verificando que JAVA_OPTS llegue al proceso Java del servidor:"
docker exec "$SERVER_CONTAINER_ID" sh -ec '
  found=false
  for process_cmdline in /proc/[0-9]*/cmdline; do
    test -r "$process_cmdline" || continue
    args="$(tr "\000" " " < "$process_cmdline" 2>/dev/null || true)"
    case "$args" in
      *-Dlogics.topModule=RubrovaCustom*)
        echo "Argumento Java activo: -Dlogics.topModule=RubrovaCustom"
        found=true
        ;;
    esac
  done
  if [ "$found" != true ]; then
    echo "JAVA_OPTS no llegó como argumento al proceso Java del servidor." >&2
    exit 1
  fi
'

echo "Diagnóstico de rutas de configuración y parámetros superiores dentro del contenedor:"
docker exec "$SERVER_CONTAINER_ID" sh -ec '
  for root in "$1" /etc/lsfusion6-server /etc/lsfusion-server /opt/lsfusion /app; do
    test -d "$root" || continue
    for file in "$root/lsfusion.properties" "$root/settings.properties" "$root/conf/settings.properties"; do
      test -f "$file" || continue
      echo "CONFIG_FILE=$file"
      grep -HnE "^[[:space:]]*logics\\\\.topModule[[:space:]]*=" "$file" || true
      grep -HnE "^[[:space:]]*logics\\\\.(includePaths|excludePaths)[[:space:]]*=" "$file" || true
    done
    find "$root" -maxdepth 4 -type f -name "lsfusion.properties" -print 2>/dev/null || true
    find "$root" -maxdepth 4 -type f -name "settings.properties" -print 2>/dev/null || true
  done
  echo "JAVA_TOP_MODULE_ARGUMENTS:"
  grep -aoE -- "-Dlogics\\\\.topModule=[^[:cntrl:]]+" /proc/1/cmdline || true
  echo "RELEVANT_ENVIRONMENT_KEYS:"
  env | cut -d= -f1 | grep -Ei "JAVA_OPTS|LOGICS|SETTINGS|CONFIG" || true
' sh "$SERVER_MOUNT_DESTINATION"

echo "6/7 Esperando respuesta web y fin de la carga completa de la lógica Rubrova"
SECONDS=0
HTTP_STATUS="000"
LOG_DIR="$COMPOSE_DIR/docker-server/logs"
START_LOG="$LOG_DIR/start.log"
STDOUT_LOG="$LOG_DIR/stdout.log"
EXPECTED_UPSTREAM_MODULES=712
EXPECTED_TOTAL_MODULES=$((EXPECTED_UPSTREAM_MODULES + 9))
MODULES_READY=false
LAST_MODULE_PROGRESS=""
MODULE_PROGRESS_CHANGED_AT=0
HTTP_DIAGNOSTIC_GRACE_SECONDS="${RUBROVA_HTTP_DIAGNOSTIC_GRACE_SECONDS:-180}"
MODULES_READY_AT=-1
while (( SECONDS < STARTUP_TIMEOUT_SECONDS )); do
  if (( SECONDS % 10 < 5 )); then
    STARTUP_LOGS="$(compose logs --no-color --tail=100 server 2>/dev/null || true)"
    if grep -Eiq "Exception while starting logics instance|Error starting server|missing .+ at|no viable alternative|mismatched input|failed to compile|compilation failed" <<< "$STARTUP_LOGS"; then
      echo "MyCompany informó un error fatal al compilar o inicializar la lógica; se cancela la espera de arranque." >&2
      printf '%s\\n' "$STARTUP_LOGS" | grep -Ei "Exception while starting logics instance|Error starting server|missing .+ at|no viable alternative|mismatched input|failed to compile|compilation failed" | tail -n 40 >&2 || true
      exit 1
    fi
  fi
  HTTP_STATUS="$(curl --noproxy '*' --silent --output "$WORK_DIR/web-response.html" --write-out '%{http_code}' --connect-timeout 3 --max-time 8 "$WEB_URL" 2>/dev/null || true)"
  if [[ "$HTTP_STATUS" == "404" ]]; then
    CLIENT_STARTUP_LOGS="$(compose logs --no-color --tail=100 client 2>/dev/null || true)"
    if grep -Eiq 'One or more listeners failed to start|startup failed due to previous errors' <<< "$CLIENT_STARTUP_LOGS"; then
      echo "Tomcat inició, pero falló el listener de ROOT.war; no se esperará el timeout general." >&2
      printf '%s\\n' "$CLIENT_STARTUP_LOGS" | tail -n 80 >&2
      show_client_tomcat_logs
      exit 1
    fi
  fi
  MODULE_PROGRESS="$(grep -hE 'Initializing main logic for module.*#[0-9]+ of [0-9]+' "$START_LOG" "$STDOUT_LOG" 2>/dev/null | tail -n 1 || true)"
  if [[ "$MODULE_PROGRESS" != "$LAST_MODULE_PROGRESS" && -n "$MODULE_PROGRESS" ]]; then
    LAST_MODULE_PROGRESS="$MODULE_PROGRESS"
    MODULE_PROGRESS_CHANGED_AT="$SECONDS"
    echo "Progreso de inicialización: $MODULE_PROGRESS"
  fi

  ALL_MODULES_READY=false
  PROGRESS_NUMBERS="$(printf '%s\n' "$MODULE_PROGRESS" | sed -nE 's/.*#([0-9]+) of ([0-9]+).*/\1 \2/p')"
  if [[ -n "$PROGRESS_NUMBERS" ]]; then
    read -r current_module total_modules <<< "$PROGRESS_NUMBERS"
    if (( current_module == total_modules && total_modules >= EXPECTED_TOTAL_MODULES )); then
      ALL_MODULES_READY=true
    elif (( current_module == total_modules && total_modules < EXPECTED_TOTAL_MODULES && SECONDS - MODULE_PROGRESS_CHANGED_AT >= 60 )); then
      echo "La inicialización terminó con $total_modules módulos; se esperaban al menos $EXPECTED_TOTAL_MODULES (MyCompany + 7 módulos propios de Rubrova + 2 fixtures temporales de CI)." >&2
      exit 1
    fi
  fi

  if [[ "$ALL_MODULES_READY" == "true" ]]; then
    if (( MODULES_READY_AT < 0 )); then MODULES_READY_AT=$SECONDS; fi
    if [[ "$HTTP_STATUS" == "000" ]] && (( SECONDS - MODULES_READY_AT >= HTTP_DIAGNOSTIC_GRACE_SECONDS )); then
      if docker exec "$CLIENT_CONTAINER_ID" sh -c 'awk '\''NR > 1 && toupper($2) ~ /:1F90$/ && $4 == "0A" { found = 1 } END { exit !found }'\'' /proc/net/tcp /proc/net/tcp6 2>/dev/null' >/dev/null 2>&1; then
        echo "Tomcat escucha en 8080 dentro del contenedor y la lógica terminó de cargar, pero el host no recibe HTTP tras ${HTTP_DIAGNOSTIC_GRACE_SECONDS}s. Se cancela la espera extendida para conservar evidencia de red." >&2
        exit 1
      fi
    fi
  else
    MODULES_READY_AT=-1
  fi

  if [[ "$HTTP_STATUS" =~ ^[23][0-9][0-9]$ && "$ALL_MODULES_READY" == "true" ]]; then
    MODULES_READY=true
    break
  fi

  if (( SECONDS % 30 < 5 )); then
    echo "Esperando inicio completo... HTTP=$HTTP_STATUS, lógica completa=$ALL_MODULES_READY, módulos esperados>=$EXPECTED_TOTAL_MODULES, transcurridos=${SECONDS}s"
    compose ps --all
  fi
  sleep 5
done

if [[ ! "$HTTP_STATUS" =~ ^[23][0-9][0-9]$ ]]; then
  echo "El cliente web no respondió HTTP 2xx/3xx en ${STARTUP_TIMEOUT_SECONDS}s; último estado: $HTTP_STATUS." >&2
  exit 1
fi
[[ -s "$WORK_DIR/web-response.html" ]] || {
  echo "El cliente web respondió HTTP $HTTP_STATUS, pero el cuerpo está vacío." >&2
  exit 1
}
if [[ "$MODULES_READY" != "true" ]]; then
  echo "El cliente web respondió HTTP $HTTP_STATUS, pero la lógica no completó la inicialización esperada." >&2
  echo "Se esperaban al menos $EXPECTED_TOTAL_MODULES módulos (712 de MyCompany 6.2 + 7 módulos propios de Rubrova + 2 fixtures temporales de CI)." >&2
  echo "Último progreso: ${LAST_MODULE_PROGRESS:-sin datos}" >&2
  exit 1
fi
echo "Cliente web disponible: HTTP $HTTP_STATUS; carga de al menos $EXPECTED_TOTAL_MODULES módulos finalizada después de ${SECONDS}s."

echo "6/8 Esperando que el servidor de aplicación escuche en TCP 7652"
RMI_TIMEOUT_SECONDS="${RUBROVA_RMI_TIMEOUT_SECONDS:-180}"
SECONDS=0
RMI_READY=false
while (( SECONDS < RMI_TIMEOUT_SECONDS )); do
  if docker exec "$SERVER_CONTAINER_ID" sh -c 'grep -iqE ":1DE4[[:space:]]+[[:xdigit:]]+:[[:xdigit:]]+[[:space:]]+0A" /proc/net/tcp /proc/net/tcp6' >/dev/null 2>&1; then
    RMI_READY=true
    break
  fi
  if (( SECONDS % 20 < 2 )); then
    echo "El servidor todavía no escucha en 7652; transcurridos=${SECONDS}s."
  fi
  sleep 2
done
if [[ "$RMI_READY" != "true" ]]; then
  echo "El servidor no abrió el puerto RMI 7652 en ${RMI_TIMEOUT_SECONDS}s." >&2
  compose logs --no-color --tail=180 server >&2 || true
  exit 1
fi
echo "Puerto RMI 7652 en escucha después de ${SECONDS}s."

echo "7/9 Esperando que finalice el arranque de la aplicación"
ONSTARTED_TIMEOUT_SECONDS="${RUBROVA_ONSTARTED_TIMEOUT_SECONDS:-180}"
SECONDS=0
ONSTARTED_READY=false
while (( SECONDS < ONSTARTED_TIMEOUT_SECONDS )); do
  SERVER_STARTUP_LOGS="$(compose logs --no-color --tail=100 server 2>/dev/null || true)"
  if grep -Fq 'Executing onStarted action finished' <<< "$SERVER_STARTUP_LOGS"; then
    ONSTARTED_READY=true
    break
  fi
  if (( SECONDS % 30 < 2 )); then
    echo "El servidor todavía está ejecutando onStarted; transcurridos=${SECONDS}s."
  fi
  sleep 2
done
if [[ "$ONSTARTED_READY" != "true" ]]; then
  echo "El servidor no confirmó el fin de onStarted en ${ONSTARTED_TIMEOUT_SECONDS}s." >&2
  printf '%s\n' "$SERVER_STARTUP_LOGS" | tail -n 100 >&2
  exit 1
fi
echo "Arranque completo: onStarted terminó después de ${SECONDS}s."
echo "Comprobando que el bootstrap dejó las tablas internas y la fecha del sistema persistidas."
DB_BOOTSTRAP_STATE="$(compose exec -T db psql -X -v ON_ERROR_STOP=1 -U postgres -d lsfusion -Atqc \
  "SELECT EXISTS (SELECT 1 FROM dumb) AND EXISTS (SELECT 1 FROM _auto WHERE time_currentdate IS NOT NULL)")" || {
  echo "No se pudo verificar el estado persistente de PostgreSQL después del arranque." >&2
  exit 1
}
if [[ "$DB_BOOTSTRAP_STATE" != "t" ]]; then
  echo "El bootstrap terminó, pero falta el registro interno dumb o la fecha del sistema en _auto." >&2
  exit 1
fi
echo "PostgreSQL verificado: dumb existe con su registro interno y Time.currentDate quedó persistida."


LOG_DIR="$COMPOSE_DIR/docker-server/logs"
count_file_matches() {
  local file="$1"
  local pattern="$2"
  local matches
  if [[ ! -f "$file" ]]; then
    printf '0\n'
    return 0
  fi
  matches="$(grep -Ec "$pattern" "$file" || true)"
  printf '%s\n' "${matches:-0}"
}

count_text_matches() {
  local content="$1"
  local marker="$2"
  local matches
  matches="$(grep -Fc -- "$marker" <<< "$content" || true)"
  printf '%s\n' "${matches:-0}"
}

extract_last_server_startup_ms() {
  local log_content="$1"
  grep -Eo 'Server has successfully started in [0-9]+ ms' <<< "$log_content" \
    | tail -n 1 | grep -Eo '[0-9]+' | tail -n 1 || true
}

count_delta_after_restart() {
  local before="$1"
  local after="$2"
  if (( after >= before )); then
    printf '%s\n' "$((after - before))"
  else
    # The application may rotate/truncate its log on process restart.
    printf '%s\n' "$after"
  fi
}

SERVER_FINAL_START_TIMEOUT_SECONDS="${RUBROVA_SERVER_FINAL_START_TIMEOUT_SECONDS:-300}"
SECONDS=0
COLD_SERVER_READY=false
COLD_SERVER_LOGS=""
COLD_SERVER_STARTUP_MS=""
while (( SECONDS < SERVER_FINAL_START_TIMEOUT_SECONDS )); do
  COLD_SERVER_LOGS="$(compose logs --no-color --tail=5000 server 2>/dev/null || true)"
  COLD_SERVER_STARTUP_MS="$(extract_last_server_startup_ms "$COLD_SERVER_LOGS")"
  if [[ "$COLD_SERVER_STARTUP_MS" =~ ^[0-9]+$ ]]; then
    COLD_SERVER_READY=true
    break
  fi
  if (( SECONDS % 20 < 2 )); then
    echo "El servidor sigue finalizando Reflection/materializaciones; transcurridos=${SECONDS}s."
  fi
  sleep 2
done
if [[ "$COLD_SERVER_READY" != "true" ]]; then
  echo "El servidor no confirmó el fin de Reflection y el arranque final en ${SERVER_FINAL_START_TIMEOUT_SECONDS}s." >&2
  printf '%s\n' "$COLD_SERVER_LOGS" | tail -n 120 >&2
  if [[ -f "$LOG_DIR/start.log" ]]; then tail -n 120 "$LOG_DIR/start.log" >&2; fi
  exit 1
fi
echo "Arranque final confirmado: el motor completó Reflection y publicó el marcador de inicio."
COLD_SQL_TIMEOUTS="$(count_file_matches "$LOG_DIR/sqlhand.log" 'SQLTimeoutException')"
COLD_MATERIALIZATION_TIMEOUTS="$(count_file_matches "$LOG_DIR/adjust.log" 'FAILED TIMEOUT')"
echo "METRIC_COLD_SERVER_STARTUP_MS=$COLD_SERVER_STARTUP_MS"
echo "METRIC_COLD_SQL_TIMEOUTS=$COLD_SQL_TIMEOUTS"
echo "METRIC_COLD_MATERIALIZATION_TIMEOUTS=$COLD_MATERIALIZATION_TIMEOUTS"

if [[ -n "${RUBROVA_PLAYWRIGHT_PYTHON:-}" ]]; then
  [[ -x "$RUBROVA_PLAYWRIGHT_PYTHON" ]] || {
    echo "No se encuentra el intérprete Playwright configurado: $RUBROVA_PLAYWRIGHT_PYTHON" >&2
    exit 1
  }
  echo "8/10 Inspeccionando el login y la pantalla autenticada con Chromium"
  RUBROVA_UI_SCREENSHOT="${RUBROVA_UI_SCREENSHOT:-$WORK_DIR/mycompany-ui.png}" \
    RUBROVA_UI_TEST_LOGIN="${RUBROVA_UI_TEST_LOGIN:-false}" \
    RUBROVA_UI_TEST_USERNAME="${RUBROVA_UI_TEST_USERNAME:-admin}" \
    RUBROVA_UI_TEST_PASSWORD="${RUBROVA_UI_TEST_PASSWORD:-}" \
    "$RUBROVA_PLAYWRIGHT_PYTHON" "$SCRIPT_DIR/inspect-mycompany-ui.py" "$WEB_URL"

  if [[ "${RUBROVA_UI_TEST_LOGIN:-false}" == "true" ]]; then
    echo "9/10 Reiniciando servidor y cliente, sin tocar PostgreSQL ni la lógica."
    SERVER_LOGS_BEFORE_RESTART="$(compose logs --no-color --tail=5000 server 2>/dev/null || true)"
    PRE_RESTART_START_EVENTS="$(count_text_matches "$SERVER_LOGS_BEFORE_RESTART" 'Server has successfully started in')"
    PRE_RESTART_ONSTARTED_EVENTS="$(count_text_matches "$SERVER_LOGS_BEFORE_RESTART" 'Executing onStarted action finished')"
    PRE_RESTART_SQL_TIMEOUTS="$(count_file_matches "$LOG_DIR/sqlhand.log" 'SQLTimeoutException')"
    PRE_RESTART_MATERIALIZATION_TIMEOUTS="$(count_file_matches "$LOG_DIR/adjust.log" 'FAILED TIMEOUT')"
  
    compose restart server
    RESTART_TIMEOUT_SECONDS="${RUBROVA_RESTART_TIMEOUT_SECONDS:-$STARTUP_TIMEOUT_SECONDS}"
    SECONDS=0
    SERVER_RESTART_READY=false
    SERVER_RESTART_LOGS=""
    while (( SECONDS < RESTART_TIMEOUT_SECONDS )); do
      SERVER_RESTART_LOGS="$(compose logs --no-color --tail=5000 server 2>/dev/null || true)"
      START_EVENTS_NOW="$(count_text_matches "$SERVER_RESTART_LOGS" 'Server has successfully started in')"
      if (( START_EVENTS_NOW > PRE_RESTART_START_EVENTS )) \
        && docker exec "$SERVER_CONTAINER_ID" sh -c 'grep -iqE ":1DE4[[:space:]]+[[:xdigit:]]+:[[:xdigit:]]+[[:space:]]+0A" /proc/net/tcp /proc/net/tcp6' >/dev/null 2>&1; then
        SERVER_RESTART_READY=true
        break
      fi
      if (( SECONDS % 30 < 2 )); then
        echo "El servidor sigue reiniciando; transcurridos=${SECONDS}s."
      fi
      sleep 2
    done
    if [[ "$SERVER_RESTART_READY" != "true" ]]; then
      echo "El servidor no completó un segundo arranque en ${RESTART_TIMEOUT_SECONDS}s." >&2
      printf '%s\n' "$SERVER_RESTART_LOGS" | tail -n 140 >&2
      if [[ -f "$LOG_DIR/start.log" ]]; then tail -n 100 "$LOG_DIR/start.log" >&2; fi
      exit 1
    fi
  
    WARM_SERVER_STARTUP_MS="$(extract_last_server_startup_ms "$SERVER_RESTART_LOGS")"
    if [[ ! "$WARM_SERVER_STARTUP_MS" =~ ^[0-9]+$ ]]; then
      echo "El segundo arranque terminó, pero no se pudo extraer su duración de start.log." >&2
      exit 1
    fi
    AFTER_RESTART_ONSTARTED_EVENTS="$(count_text_matches "$SERVER_RESTART_LOGS" 'Executing onStarted action finished')"
    AFTER_RESTART_SQL_TIMEOUTS="$(count_file_matches "$LOG_DIR/sqlhand.log" 'SQLTimeoutException')"
    AFTER_RESTART_MATERIALIZATION_TIMEOUTS="$(count_file_matches "$LOG_DIR/adjust.log" 'FAILED TIMEOUT')"
    WARM_ONSTARTED_EVENTS="$(count_delta_after_restart "$PRE_RESTART_ONSTARTED_EVENTS" "$AFTER_RESTART_ONSTARTED_EVENTS")"
    WARM_SQL_TIMEOUTS="$(count_delta_after_restart "$PRE_RESTART_SQL_TIMEOUTS" "$AFTER_RESTART_SQL_TIMEOUTS")"
    WARM_MATERIALIZATION_TIMEOUTS="$(count_delta_after_restart "$PRE_RESTART_MATERIALIZATION_TIMEOUTS" "$AFTER_RESTART_MATERIALIZATION_TIMEOUTS")"
    echo "METRIC_WARM_SERVER_STARTUP_MS=$WARM_SERVER_STARTUP_MS"
    echo "METRIC_WARM_ONSTARTED_EVENTS=$WARM_ONSTARTED_EVENTS"
    echo "METRIC_WARM_SQL_TIMEOUTS=$WARM_SQL_TIMEOUTS"
    echo "METRIC_WARM_MATERIALIZATION_TIMEOUTS=$WARM_MATERIALIZATION_TIMEOUTS"
  
    # Restart the browser client after the application server has completed startup.
    compose restart client
    SECONDS=0
    CLIENT_RESTART_READY=false
    while (( SECONDS < RESTART_TIMEOUT_SECONDS )); do
      HTTP_STATUS="$(curl --silent --output "$WORK_DIR/restart-web-response.html" \
        --write-out '%{http_code}' --connect-timeout 3 --max-time 8 "$WEB_URL" 2>/dev/null || true)"
      if [[ "$HTTP_STATUS" =~ ^[23][0-9][0-9]$ ]] && [[ -s "$WORK_DIR/restart-web-response.html" ]]; then
        CLIENT_RESTART_READY=true
        break
      fi
      if (( SECONDS % 30 < 2 )); then
        echo "El cliente web todavía no responde después del reinicio; HTTP=${HTTP_STATUS:-sin respuesta}, transcurridos=${SECONDS}s."
      fi
      sleep 2
    done
    if [[ "$CLIENT_RESTART_READY" != "true" ]]; then
      echo "El cliente web no se recuperó después del reinicio en ${RESTART_TIMEOUT_SECONDS}s." >&2
      compose logs --no-color --tail=160 client >&2 || true
      exit 1
    fi
    echo "Cliente web recuperado después de reiniciar; HTTP $HTTP_STATUS."
  
    ORIGINAL_SCREENSHOT="${RUBROVA_UI_SCREENSHOT:-$WORK_DIR/mycompany-ui.png}"
    RESTART_SCREENSHOT="${ORIGINAL_SCREENSHOT%.*}-after-restart.${ORIGINAL_SCREENSHOT##*.}"
    echo "Iniciando sesión en una ventana nueva y verificando sólo los datos persistidos; no se crea otra venta."
    RUBROVA_UI_SCREENSHOT="$RESTART_SCREENSHOT" \
      RUBROVA_UI_TEST_LOGIN="true" \
      RUBROVA_UI_TEST_USERNAME="${RUBROVA_UI_TEST_USERNAME:-admin}" \
      RUBROVA_UI_TEST_PASSWORD="${RUBROVA_UI_TEST_PASSWORD:-}" \
      RUBROVA_UI_READY_TIMEOUT_SECONDS="${RUBROVA_UI_READY_TIMEOUT_SECONDS:-180}" \
      RUBROVA_UI_VERIFY_PERSISTED_ONLY="true" \
      "$RUBROVA_PLAYWRIGHT_PYTHON" "$SCRIPT_DIR/inspect-mycompany-ui.py" "$WEB_URL"
    echo "METRIC_RESTART_PERSISTENCE_CHECK=passed"
  else
    echo "AVISO: se omite el reinicio porque la inspección inicial no ejecutó el login funcional."
  fi
else
  echo "AVISO: se omiten reinicio y comprobación de persistencia porque Playwright no está configurado."
  echo "AVISO: se omitió la inspección de Chromium porque RUBROVA_PLAYWRIGHT_PYTHON no está configurado."
fi

echo "10/10 Recopilando evidencia del runtime, la extensión y las imágenes"
compose ps

echo "Configuración efectiva de los cuatro servicios (sin valores de entorno):"
for service_name in $SERVICES; do
  service_container="$(compose ps -a -q "$service_name" | head -n 1)"
  [[ -n "$service_container" ]] || continue
  docker inspect --format 'SERVICE={{.Name}} IMAGE={{.Config.Image}} PATH={{.Path}} ARGS={{json .Args}} WORKDIR={{.Config.WorkingDir}}' "$service_container"
  docker inspect --format '{{range .Mounts}}{{println "MOUNT" .Source "->" .Destination}}{{end}}' "$service_container"
  docker inspect --format '{{range .Config.Env}}{{println .}}{{end}}' "$service_container" | sed 's/=.*$/=<oculto>/'
done
echo "Parámetros logics.* del settings.properties montado:"
grep -nE '^[[:space:]]*logics\.' "$SETTINGS_FILE" || true
echo "Últimos registros específicos del servicio logics:"
compose logs --no-color --tail=120 logics || true

echo "Imágenes resueltas por el Compose:"
IMAGES="$(compose config --images)"
printf '%s\n' "$IMAGES"
while IFS= read -r image_name; do
  [[ -n "$image_name" ]] || continue
  local_service=""
  case "$image_name" in
    rubrova/server:6.2-*) local_service=server ;;
    rubrova/logics:6.2-*) local_service=logics ;;
    rubrova/client:6.2-*) local_service=client ;;
    rubrova/mock-provider:6.2-*) local_service=mock-provider ;;
  esac
  if [[ -n "$local_service" ]]; then
    local_image_id="$(docker image inspect --format '{{.Id}}' "$image_name" 2>/dev/null || true)"
    container_id="$(compose ps -a -q "$local_service" | head -n 1)"
    if [[ ! "$local_image_id" =~ ^sha256:[0-9a-f]{64}$ || -z "$container_id" ]]; then
      echo "No se pudo identificar la imagen o el contenedor local de $local_service: $image_name" >&2
      exit 1
    fi
    container_image_id="$(docker inspect --format '{{.Image}}' "$container_id" 2>/dev/null || true)"
    if [[ "$container_image_id" != "$local_image_id" ]]; then
      echo "El servicio $local_service no ejecuta la imagen Rubrova construida: imagen=$local_image_id, contenedor=${container_image_id:-ninguno}" >&2
      exit 1
    fi
    printf 'IMAGEN LOCAL VERIFICADA %s -> %s (servicio %s)\\n' "$image_name" "$local_image_id" "$local_service"
    continue
  fi

  image_digest="$(docker image inspect --format '{{index .RepoDigests 0}}' "$image_name" 2>/dev/null || true)"
  expected_digest="${image_name##*@}"
  actual_digest="${image_digest##*@}"
  if [[ -z "$expected_digest" || "$expected_digest" == "$image_name" ]]; then
    echo "La imagen externa no tiene un digest fijado en el override: $image_name" >&2
    exit 1
  fi
  if [[ -z "$image_digest" || "$image_digest" == "<no value>" || "$actual_digest" != "$expected_digest" ]]; then
    echo "Digest de imagen externa distinto al fijado para $image_name: esperado $expected_digest, recibido ${actual_digest:-ninguno}" >&2
    exit 1
  fi
  printf 'DIGEST EXTERNO VERIFICADO %s -> %s\\n' "$image_name" "$image_digest"
done <<< "$IMAGES"

LOG_DIR="$COMPOSE_DIR/docker-server/logs"
RUBROVA_CUSTOM_LOG_EVIDENCE=false
RUBROVA_LOCALIZATION_LOG_EVIDENCE=false
RUBROVA_RESILIENCE_LOG_EVIDENCE=false
RUBROVA_REPLENISHMENT_EXPORT_LOG_EVIDENCE=false
RUBROVA_RETAIL_RETURNS_LOG_EVIDENCE=false
RUBROVA_RETAIL_REFUND_LIMITS_LOG_EVIDENCE=false
RUBROVA_RETAIL_CASH_EXPENSES_LOG_EVIDENCE=false
RUBROVA_CI_SALES_LOG_EVIDENCE=false
RUBROVA_CI_REPLENISHMENT_LOG_EVIDENCE=false
echo "Archivos creados en docker-server (primeros 80):"
find "$COMPOSE_DIR/docker-server" -maxdepth 3 -type f -print | sort | head -n 80 || true
if [[ -d "$LOG_DIR" ]]; then
  echo "Archivos de log del servidor:"
  for log_file in "$LOG_DIR"/*.log; do
    [[ -f "$log_file" ]] || continue
    printf '%s (%s bytes)\n' "$(basename "$log_file")" "$(wc -c < "$log_file" | tr -d ' ')"
    case "$(basename "$log_file")" in
      start.log|stdout.log|stderr.log|server-remote.log)
        echo "--- Últimas 80 líneas: $(basename "$log_file") ---"
        tail -n 80 "$log_file"
        ;;
    esac
    matches="$(grep -Ein 'RubrovaCustom|RubrovaPOSLocalization|RubrovaIntegrationResilience|RubrovaPaymentTerminals|RubrovaReplenishmentExport|RubrovaRetailReturns|RubrovaRetailRefundLimits|RubrovaRetailCashExpenses|RubrovaCISalesFixture|RubrovaCIReplenishmentFixture|topModule|Exception|ERROR|Failed|not found|syntax|module|successfully started' "$log_file" | tail -n 40 || true)"
    if [[ -n "$matches" ]]; then
      printf '%s\n%s\n' "--- Coincidencias: $(basename "$log_file") ---" "$matches"
      if grep -Fq 'RubrovaCustom' <<< "$matches"; then
        RUBROVA_CUSTOM_LOG_EVIDENCE=true
      fi
      if grep -Fq 'RubrovaPOSLocalization' <<< "$matches"; then
        RUBROVA_LOCALIZATION_LOG_EVIDENCE=true
      fi
      if grep -Fq 'RubrovaIntegrationResilience' <<< "$matches"; then
        RUBROVA_RESILIENCE_LOG_EVIDENCE=true
      fi
      if grep -Fq 'RubrovaReplenishmentExport' <<< "$matches"; then
        RUBROVA_REPLENISHMENT_EXPORT_LOG_EVIDENCE=true
      fi
      if grep -Fq 'RubrovaRetailReturns' <<< "$matches"; then
        RUBROVA_RETAIL_RETURNS_LOG_EVIDENCE=true
      fi
      if grep -Fq 'RubrovaRetailRefundLimits' <<< "$matches"; then
        RUBROVA_RETAIL_REFUND_LIMITS_LOG_EVIDENCE=true
      fi
      if grep -Fq 'RubrovaRetailCashExpenses' <<< "$matches"; then
        RUBROVA_RETAIL_CASH_EXPENSES_LOG_EVIDENCE=true
      fi
      if grep -Fq 'RubrovaCISalesFixture' <<< "$matches"; then
        RUBROVA_CI_SALES_LOG_EVIDENCE=true
      fi
      if grep -Fq 'RubrovaCIReplenishmentFixture' <<< "$matches"; then
        RUBROVA_CI_REPLENISHMENT_LOG_EVIDENCE=true
      fi
    fi
  done
else
  echo "No se encontró el directorio de logs esperado: $LOG_DIR"
fi

SERVER_LOGS="$(compose logs --no-color --tail=180 server 2>&1 || true)"
SERVER_MATCHES="$(printf '%s\n' "$SERVER_LOGS" | grep -Ei 'Rubrova|topModule|module|logic|compile|ERROR|Exception|WARN|failed|successfully started' | tail -n 80 || true)"
if [[ -n "$SERVER_MATCHES" ]]; then
  echo "Mensajes relevantes del servicio server:"
  printf '%s\n' "$SERVER_MATCHES"
  if grep -Fq 'RubrovaCustom' <<< "$SERVER_MATCHES"; then
    RUBROVA_CUSTOM_LOG_EVIDENCE=true
  fi
  if grep -Fq 'RubrovaPOSLocalization' <<< "$SERVER_MATCHES"; then
    RUBROVA_LOCALIZATION_LOG_EVIDENCE=true
  fi
  if grep -Fq 'RubrovaIntegrationResilience' <<< "$SERVER_MATCHES"; then
    RUBROVA_RESILIENCE_LOG_EVIDENCE=true
  fi
  if grep -Fq 'RubrovaReplenishmentExport' <<< "$SERVER_MATCHES"; then
    RUBROVA_REPLENISHMENT_EXPORT_LOG_EVIDENCE=true
  fi
  if grep -Fq 'RubrovaRetailReturns' <<< "$SERVER_MATCHES"; then
    RUBROVA_RETAIL_RETURNS_LOG_EVIDENCE=true
  fi
  if grep -Fq 'RubrovaRetailRefundLimits' <<< "$SERVER_MATCHES"; then
    RUBROVA_RETAIL_REFUND_LIMITS_LOG_EVIDENCE=true
  fi
  if grep -Fq 'RubrovaRetailCashExpenses' <<< "$SERVER_MATCHES"; then
    RUBROVA_RETAIL_CASH_EXPENSES_LOG_EVIDENCE=true
  fi
  if grep -Fq 'RubrovaCISalesFixture' <<< "$SERVER_MATCHES"; then
    RUBROVA_CI_SALES_LOG_EVIDENCE=true
  fi
  if grep -Fq 'RubrovaCIReplenishmentFixture' <<< "$SERVER_MATCHES"; then
    RUBROVA_CI_REPLENISHMENT_LOG_EVIDENCE=true
  fi
else
  echo "Últimas líneas del servicio server:"
  printf '%s\n' "$SERVER_LOGS" | tail -n 60
fi

if [[ "$RUBROVA_CUSTOM_LOG_EVIDENCE" != "true" || "$RUBROVA_LOCALIZATION_LOG_EVIDENCE" != "true" || "$RUBROVA_RESILIENCE_LOG_EVIDENCE" != "true" || "$RUBROVA_REPLENISHMENT_EXPORT_LOG_EVIDENCE" != "true" || "$RUBROVA_RETAIL_RETURNS_LOG_EVIDENCE" != "true" || "$RUBROVA_RETAIL_REFUND_LIMITS_LOG_EVIDENCE" != "true" || "$RUBROVA_RETAIL_CASH_EXPENSES_LOG_EVIDENCE" != "true" || "$RUBROVA_CI_SALES_LOG_EVIDENCE" != "true" || "$RUBROVA_CI_REPLENISHMENT_LOG_EVIDENCE" != "true" ]]; then
  echo "No se encontró evidencia de carga de los módulos Rubrova y las dos fixtures CI: RubrovaCustom=$RUBROVA_CUSTOM_LOG_EVIDENCE, RubrovaPOSLocalization=$RUBROVA_LOCALIZATION_LOG_EVIDENCE, RubrovaIntegrationResilience=$RUBROVA_RESILIENCE_LOG_EVIDENCE, RubrovaReplenishmentExport=$RUBROVA_REPLENISHMENT_EXPORT_LOG_EVIDENCE, RubrovaRetailReturns=$RUBROVA_RETAIL_RETURNS_LOG_EVIDENCE, RubrovaRetailRefundLimits=$RUBROVA_RETAIL_REFUND_LIMITS_LOG_EVIDENCE, RubrovaRetailCashExpenses=$RUBROVA_RETAIL_CASH_EXPENSES_LOG_EVIDENCE, RubrovaCISalesFixture=$RUBROVA_CI_SALES_LOG_EVIDENCE, RubrovaCIReplenishmentFixture=$RUBROVA_CI_REPLENISHMENT_LOG_EVIDENCE." >&2
  exit 1
fi
echo "Los registros confirman los módulos Rubrova, el fixture de precios y la fixture de abastecimiento CI."

echo "OK: MyCompany 6.2 arrancó, el POS confirmó una venta sintética y CI concilió pago, caja e inventario. Esto no sustituye la aceptación de devoluciones, cierre, seguridad ni backup/restore."
