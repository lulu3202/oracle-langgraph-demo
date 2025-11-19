from src.database.oracle_client import OracleClient
import pytest

class TestSqlAgent:
    @pytest.fixture(scope="module")
    def setup_database(self):
        self.oracle_client = OracleClient()
        self.oracle_client.connect()
        yield
        self.oracle_client.disconnect()

    def test_query_ticket_related(self, setup_database):
        query = "SELECT * FROM support_tickets WHERE ticket_id = '12345'"
        result = self.oracle_client.execute_query(query)
        assert isinstance(result, list)
        assert len(result) > 0
        assert 'ticket_id' in result[0]

    def test_query_non_ticket_related(self, setup_database):
        query = "SELECT * FROM support_tickets WHERE ticket_id = 'nonexistent'"
        result = self.oracle_client.execute_query(query)
        assert isinstance(result, list)
        assert len(result) == 0

    def test_invalid_query(self, setup_database):
        query = "SELECT * FROM non_existing_table"
        with pytest.raises(Exception):
            self.oracle_client.execute_query(query)