from cassandra.concurrent import execute_concurrent_with_args
from datetime import datetime

class TelemetryService:
    def __init__(self, session):
        self.session = session
        # Prepared statement para evitar recompilar la query en cada escritura masiva
        self.insert_stmt = self.session.prepare("""
            INSERT INTO sensor_metrics (device_id, timestamp, temperature, humidity, battery_level)
            VALUES (?, ?, ?, ?, ?)
        """)

    def registrar_metrica(self, device_id: str, ts: datetime, temp: float, hum: float, bat: int):
        self.session.execute(self.insert_stmt, (device_id, ts, temp, hum, bat))

    def ingesta_masiva(self, lote_metricas: list):
        """Ejecuta inserciones en paralelo aprovechando la arquitectura de Cassandra."""
        results = execute_concurrent_with_args(self.session, self.insert_stmt, lote_metricas)
        return len(results)

    def obtener_ultimas_metricas(self, device_id: str, limite: int = 5):
        query = "SELECT * FROM sensor_metrics WHERE device_id = %s LIMIT %s;"
        return list(self.session.execute(query, (device_id, limite)))

    def obtener_rango_fechas(self, device_id: str, inicio: datetime, fin: datetime):
        query = """
            SELECT timestamp, temperature, humidity 
            FROM sensor_metrics 
            WHERE device_id = %s AND timestamp >= %s AND timestamp <= %s;
        """
        return list(self.session.execute(query, (device_id, inicio, fin)))