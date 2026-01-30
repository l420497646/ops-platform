from locust import HttpUser, task, between, events


class LoadTestUser(HttpUser):
    wait_time = between(1, 3)
    host = "http://localhost:8000"

    @task
    def list_alerts(self):
        self.client.get("/api/v1/alerts/")

    @task
    def get_alert_detail(self):
        import random
        alert_id = random.randint(1, 200)
        self.client.get(f"/api/v1/alerts/{alert_id}/")

    @task(3)
    def create_alert(self):
        import random
        i = random.randint(1, 1000)
        self.client.post("/api/v1/alerts/", json={
            'fingerprint': f'loadtest-{i}',
            'title': f'Load Test Alert {i}',
            'description': 'Load test alert',
            'severity': 'critical',
            'status': 'firing',
            'source': 'prometheus',
        })