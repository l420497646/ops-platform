"""
Test suite for Docker Compose infrastructure setup.

This module contains tests to verify that all Docker services
are properly configured and running correctly.
"""
import subprocess
import pytest
import os


class TestDockerComposeConfig:
    """Tests for Docker Compose configuration validation."""

    @pytest.fixture
    def docker_compose_content(self):
        """Load docker-compose.yml content."""
        with open("docker-compose.yml", "r") as f:
            return f.read()

    def test_docker_compose_file_exists(self):
        """Verify docker-compose.yml file exists."""
        assert os.path.exists("docker-compose.yml"), \
            "docker-compose.yml must exist in the project root"

    def test_docker_compose_has_postgres_service(self, docker_compose_content):
        """Verify PostgreSQL service is defined."""
        assert "postgres:" in docker_compose_content, \
            "PostgreSQL service must be defined in docker-compose.yml"

    def test_docker_compose_has_redis_service(self, docker_compose_content):
        """Verify Redis service is defined."""
        assert "redis:" in docker_compose_content, \
            "Redis service must be defined in docker-compose.yml"

    def test_docker_compose_has_elasticsearch_service(self, docker_compose_content):
        """Verify Elasticsearch service is defined."""
        assert "elasticsearch:" in docker_compose_content, \
            "Elasticsearch service must be defined in docker-compose.yml"

    def test_docker_compose_has_timescaledb(self, docker_compose_content):
        """Verify TimescaleDB image is used for PostgreSQL."""
        assert "timescale" in docker_compose_content.lower() or \
               "timescaledb" in docker_compose_content.lower(), \
            "TimescaleDB image must be used for PostgreSQL service"

    def test_docker_compose_has_health_checks(self, docker_compose_content):
        """Verify all services have health checks configured."""
        assert "healthcheck:" in docker_compose_content, \
            "Health checks must be defined for services"

    def test_docker_compose_has_networks(self, docker_compose_content):
        """Verify network configuration exists."""
        assert "networks:" in docker_compose_content, \
            "Network configuration must be defined"

    def test_docker_compose_has_volumes(self, docker_compose_content):
        """Verify volume configuration exists."""
        assert "volumes:" in docker_compose_content, \
            "Volume configuration must be defined"


class TestEnvironmentFile:
    """Tests for environment file configuration."""

    def test_env_example_exists(self):
        """Verify .env.example file exists."""
        assert os.path.exists(".env.example"), \
            ".env.example must exist in the project root"

    @pytest.fixture
    def env_content(self):
        """Load .env.example content."""
        with open(".env.example", "r") as f:
            return f.read()

    def test_env_has_postgres_config(self, env_content):
        """Verify PostgreSQL environment variables are defined."""
        assert "POSTGRES_PASSWORD" in env_content, \
            "POSTGRES_PASSWORD must be defined in .env.example"
        assert "POSTGRES_USER" in env_content, \
            "POSTGRES_USER must be defined in .env.example"
        assert "POSTGRES_DB" in env_content, \
            "POSTGRES_DB must be defined in .env.example"

    def test_env_has_redis_config(self, env_content):
        """Verify Redis environment variables are defined."""
        assert "REDIS_PORT" in env_content, \
            "REDIS_PORT must be defined in .env.example"

    def test_env_has_elasticsearch_config(self, env_content):
        """Verify Elasticsearch environment variables are defined."""
        assert "ELASTICSEARCH_PORT" in env_content, \
            "ELASTICSEARCH_PORT must be defined in .env.example"


class TestDockerIgnore:
    """Tests for .dockerignore configuration."""

    def test_dockerignore_exists(self):
        """Verify .dockerignore file exists."""
        assert os.path.exists(".dockerignore"), \
            ".dockerignore must exist in the project root"

    @pytest.fixture
    def dockerignore_content(self):
        """Load .dockerignore content."""
        with open(".dockerignore", "r") as f:
            return f.read()

    def test_dockerignore_has_git(self, dockerignore_content):
        """Verify .git is ignored."""
        assert ".git" in dockerignore_content, \
            ".git must be in .dockerignore"

    def test_dockerignore_has_python_cache(self, dockerignore_content):
        """Verify Python cache directories are ignored."""
        assert "__pycache__/" in dockerignore_content, \
            "__pycache__/ must be in .dockerignore"

    def test_dockerignore_has_env_files(self, dockerignore_content):
        """Verify environment files are ignored."""
        assert ".env" in dockerignore_content, \
            ".env must be in .dockerignore"


class TestInitScripts:
    """Tests for database initialization scripts."""

    def test_init_scripts_directory_exists(self):
        """Verify init-scripts directory exists."""
        assert os.path.exists("init-scripts"), \
            "init-scripts directory must exist"

    def test_timescale_init_script_exists(self):
        """Verify TimescaleDB initialization script exists."""
        script_path = "init-scripts/01-timescale-init.sql"
        assert os.path.exists(script_path), \
            f"{script_path} must exist for TimescaleDB initialization"


# Run validation commands (these will fail if Docker is not available)
class TestDockerCommands:
    """Integration tests requiring Docker daemon."""

    @pytest.mark.skipif(
        not subprocess.run(
            ["which", "docker-compose"],
            capture_output=True
        ).stdout,
        reason="Docker Compose not available"
    )
    def test_docker_compose_config_validation(self):
        """Validate docker-compose.yml syntax."""
        result = subprocess.run(
            ["docker-compose", "config"],
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, \
            f"Docker Compose config validation failed: {result.stderr}"
