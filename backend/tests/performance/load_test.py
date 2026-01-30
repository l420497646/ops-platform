from locust import HttpUser, task, between


class AlertUser(HttpUser):
    wait_time = between(1, 5)
    host = "http://localhost:8000"
    
    @task
    def list_alerts(self):
        self.client.get("/api/v1/alerts/")