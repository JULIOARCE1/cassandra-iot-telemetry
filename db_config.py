import os
from dotenv import load_dotenv
from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider

load_dotenv()

CASSANDRA_HOSTS = os.getenv("CASSANDRA_HOSTS", "127.0.0.1").split(",")
CASSANDRA_PORT = int(os.getenv("CASSANDRA_PORT", 9042))
CASSANDRA_USER = os.getenv("CASSANDRA_USER")
CASSANDRA_PASSWORD = os.getenv("CASSANDRA_PASSWORD")

def init_cassandra():
    auth_provider = None
    if CASSANDRA_USER and CASSANDRA_PASSWORD:
        auth_provider = PlainTextAuthProvider(
            username=CASSANDRA_USER, 
            password=CASSANDRA_PASSWORD
        )

    cluster = Cluster(
        contact_points=CASSANDRA_HOSTS,
        port=CASSANDRA_PORT,
        auth_provider=auth_provider
    )
    session = cluster.connect()
    return cluster, session