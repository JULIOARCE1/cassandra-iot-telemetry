from datetime import datetime, timedelta
import random
from db_config import init_cassandra
from iot_service import TelemetryService

if __name__ == "__main__":
    cluster, session = init_cassandra()
    service = TelemetryService(session)

    # 1. Simular lote de 20 eventos IoT para dos dispositivos
    dispositivos = ["SENSOR-BOSQUE-01", "SENSOR-BOSQUE-02"]
    ahora = datetime.utcnow()
    datos_lote = []

    for i in range(10):
        for dev in dispositivos:
            ts = ahora - timedelta(minutes=i * 5)
            temp = round(random.uniform(18.0, 32.5), 2)
            hum = round(random.uniform(40.0, 80.0), 2)
            bat = random.randint(85, 100)
            datos_lote.append((dev, ts, temp, hum, bat))

    print(f"Insertando {len(datos_lote)} registros en Cassandra...")
    service.ingesta_masiva(datos_lote)

    # 2. Consultar las últimas 3 métricas del primer sensor
    print("\n--- Últimas 3 lecturas de SENSOR-BOSQUE-01 ---")
    filas = service.obtener_ultimas_metricas("SENSOR-BOSQUE-01", limite=3)
    for f in filas:
        print(f"Timestamp: {f.timestamp} | Temp: {f.temperature}°C | Hum: {f.humidity}% | Bat: {f.battery_level}%")

    # 3. Consulta de rango temporal (Slice Query)
    inicio = ahora - timedelta(minutes=20)
    print(f"\n--- Lecturas de los últimos 20 min ---")
    rango = service.obtener_rango_fechas("SENSOR-BOSQUE-01", inicio, ahora)
    for r in rango:
        print(f"Hora: {r.timestamp} | Temp: {r.temperature}°C")

    # Cerrar conexiones
    cluster.shutdown()