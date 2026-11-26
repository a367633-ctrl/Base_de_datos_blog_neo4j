import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable, AuthError

load_dotenv()


class Neo4jConnection:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Neo4jConnection, cls).__new__(cls)
            cls._instance._driver = None
        return cls._instance

    def connect(self):
        if self._driver is None:
            uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
            user = os.getenv("NEO4J_USER", "neo4j")
            password = os.getenv("NEO4J_PASSWORD", "password")
            try:
                self._driver = GraphDatabase.driver(uri, auth=(user, password))
                self._driver.verify_connectivity()
            except (AuthError, ServiceUnavailable):
                self._driver = None
                raise
        return self._driver

    def get_session(self):
        if self._driver is None:
            self.connect()
        database = os.getenv("NEO4J_DATABASE", "neo4j")
        return self._driver.session(database=database)

    def close(self):
        if self._driver is not None:
            self._driver.close()
            self._driver = None
