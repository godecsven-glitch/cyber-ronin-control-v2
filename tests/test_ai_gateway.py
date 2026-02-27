"""Tests for AI Gateway cost-controlled routing and caching."""

import hashlib
import json
from unittest.mock import Mock, patch

import pytest

from backend.services.ai_gateway import (
    AIGateway,
    AIRequest,
    AIResponse,
    ModelTier,
    TOKEN_LIMITS,
)
from core.exceptions import LLMTransportError


class TestModelRouting:
    """Test agent-aware model routing logic."""

    def test_shogun_routes_to_haiku(self):
        """SHOGUN agent routes to Haiku for orchestration."""
        gateway = AIGateway()
        request = AIRequest(
            agent="SHOGUN",
            task_type="routing",
            input_data={"test": "data"},
        )

        model = gateway._select_model(request)

        assert model == ModelTier.HAIKU

    def test_specialist_routes_to_sonnet(self):
        """Specialist agents route to Sonnet by default."""
        gateway = AIGateway()

        for agent in ["KAITO", "HANA", "RYU", "AKIRA", "AIKO"]:
            request = AIRequest(
                agent=agent,
                task_type="analysis",
                input_data={"test": "data"},
            )

            model = gateway._select_model(request)

            assert model == ModelTier.SONNET, f"{agent} should route to Sonnet"

    def test_low_complexity_downgrades_to_haiku(self):
        """Low complexity tasks downgrade to Haiku."""
        gateway = AIGateway()
        request = AIRequest(
            agent="KAITO",
            task_type="classification",
            input_data={"test": "data"},
            complexity="low",
        )

        model = gateway._select_model(request)

        assert model == ModelTier.HAIKU

    def test_escalation_upgrades_to_opus(self):
        """Escalation level >= 1 upgrades to Opus."""
        gateway = AIGateway()
        request = AIRequest(
            agent="KAITO",
            task_type="reasoning",
            input_data={"test": "data"},
            escalation_level=1,
        )

        model = gateway._select_model(request)

        assert model == ModelTier.OPUS

    def test_force_model_override(self):
        """Force model parameter overrides routing logic."""
        gateway = AIGateway()
        request = AIRequest(
            agent="SHOGUN",
            task_type="routing",
            input_data={"test": "data"},
            force_model=ModelTier.OPUS,
        )

        model = gateway._select_model(request)

        assert model == ModelTier.OPUS


class TestTokenLimits:
    """Test token cap enforcement per task type."""

    def test_classification_token_limit(self):
        """Classification tasks limited to 500 tokens."""
        gateway = AIGateway()

        limit = gateway._get_token_limit("classification")

        assert limit == 500

    def test_section_generation_token_limit(self):
        """Section generation limited to 1500 tokens."""
        gateway = AIGateway()

        limit = gateway._get_token_limit("section_generation")

        assert limit == 1500

    def test_analysis_token_limit(self):
        """Analysis tasks limited to 3000 tokens."""
        gateway = AIGateway()

        limit = gateway._get_token_limit("analysis")

        assert limit == 3000

    def test_reasoning_token_limit(self):
        """Reasoning tasks limited to 4000 tokens."""
        gateway = AIGateway()

        limit = gateway._get_token_limit("reasoning")

        assert limit == 4000

    def test_unknown_task_uses_default_limit(self):
        """Unknown task types use default limit."""
        gateway = AIGateway()

        limit = gateway._get_token_limit("unknown_task_type")

        assert limit == TOKEN_LIMITS["default"]


class TestRequestCaching:
    """Test hash-based request caching."""

    def test_cache_hit_returns_cached_response(self, monkeypatch):
        """Cache hit returns cached response without calling Claude API."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        gateway = AIGateway()
        request = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"question": "What is the cost?"},
        )

        # First call - cache miss
        with patch.object(gateway, "_call_claude") as mock_call:
            mock_response = Mock()
            mock_response.content = [Mock(text="Test response")]
            mock_response.usage.input_tokens = 100
            mock_response.usage.output_tokens = 200
            mock_call.return_value = mock_response

            response1 = gateway.generate(request)

            assert mock_call.call_count == 1
            assert response1.from_cache is False

        # Second call - cache hit
        with patch.object(gateway, "_call_claude") as mock_call:
            response2 = gateway.generate(request)

            assert mock_call.call_count == 0  # API not called
            assert response2.from_cache is True
            assert response2.content == "Test response"
            assert response2.estimated_cost == 0.0  # Cache hit = $0

    def test_different_inputs_not_cached(self, monkeypatch):
        """Different input data results in cache miss."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        gateway = AIGateway()

        request1 = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"question": "First question"},
        )

        request2 = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"question": "Second question"},
        )

        # Both requests should have different hashes
        hash1 = gateway._compute_hash(request1)
        hash2 = gateway._compute_hash(request2)

        assert hash1 != hash2

    def test_cache_hash_consistency(self):
        """Same input produces same hash (deterministic)."""
        gateway = AIGateway()

        request1 = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"question": "Test question", "context": "Some context"},
        )

        request2 = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"question": "Test question", "context": "Some context"},
        )

        hash1 = gateway._compute_hash(request1)
        hash2 = gateway._compute_hash(request2)

        assert hash1 == hash2


class TestCostEstimation:
    """Test cost estimation for different models."""

    def test_haiku_cost_estimation(self):
        """Haiku cost calculated correctly."""
        gateway = AIGateway()

        cost = gateway._estimate_cost(
            model=ModelTier.HAIKU,
            tokens_input=1_000_000,  # 1M tokens
            tokens_output=1_000_000,  # 1M tokens
        )

        # Haiku: $0.25 in + $1.25 out = $1.50 per 1M tokens each
        expected_cost = 0.25 + 1.25
        assert cost == pytest.approx(expected_cost)

    def test_sonnet_cost_estimation(self):
        """Sonnet cost calculated correctly."""
        gateway = AIGateway()

        cost = gateway._estimate_cost(
            model=ModelTier.SONNET,
            tokens_input=1_000_000,
            tokens_output=1_000_000,
        )

        # Sonnet: $3.00 in + $15.00 out = $18.00 per 1M tokens each
        expected_cost = 3.00 + 15.00
        assert cost == pytest.approx(expected_cost)

    def test_opus_cost_estimation(self):
        """Opus cost calculated correctly."""
        gateway = AIGateway()

        cost = gateway._estimate_cost(
            model=ModelTier.OPUS,
            tokens_input=1_000_000,
            tokens_output=1_000_000,
        )

        # Opus: $15.00 in + $75.00 out = $90.00 per 1M tokens each
        expected_cost = 15.00 + 75.00
        assert cost == pytest.approx(expected_cost)

    def test_small_request_cost(self):
        """Small request costs calculated correctly."""
        gateway = AIGateway()

        cost = gateway._estimate_cost(
            model=ModelTier.SONNET,
            tokens_input=100,  # 100 tokens
            tokens_output=200,  # 200 tokens
        )

        # Sonnet: (100/1M * $3) + (200/1M * $15) = $0.0003 + $0.003 = $0.0033
        expected_cost = (100 / 1_000_000 * 3.00) + (200 / 1_000_000 * 15.00)
        assert cost == pytest.approx(expected_cost)


class TestUsageLogging:
    """Test usage logging and observability."""

    def test_usage_logged_on_cache_miss(self, monkeypatch):
        """Usage logged when API is called."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        gateway = AIGateway()
        request = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"test": "data"},
        )

        with patch.object(gateway, "_call_claude") as mock_call:
            mock_response = Mock()
            mock_response.content = [Mock(text="Test response")]
            mock_response.usage.input_tokens = 150
            mock_response.usage.output_tokens = 250
            mock_call.return_value = mock_response

            gateway.generate(request)

            # Check usage log
            assert len(gateway._usage_log) == 1
            entry = gateway._usage_log[0]
            assert entry.agent == "KAITO"
            assert entry.task_type == "analysis"
            assert entry.tokens_input == 150
            assert entry.tokens_output == 250
            assert entry.from_cache is False

    def test_usage_logged_on_cache_hit(self, monkeypatch):
        """Usage logged when cache is hit."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        gateway = AIGateway()
        request = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"test": "data"},
        )

        # First call - cache miss
        with patch.object(gateway, "_call_claude") as mock_call:
            mock_response = Mock()
            mock_response.content = [Mock(text="Test response")]
            mock_response.usage.input_tokens = 100
            mock_response.usage.output_tokens = 200
            mock_call.return_value = mock_response

            gateway.generate(request)

        # Second call - cache hit
        gateway.generate(request)

        # Check usage log has both entries
        assert len(gateway._usage_log) == 2
        assert gateway._usage_log[0].from_cache is False
        assert gateway._usage_log[1].from_cache is True
        assert gateway._usage_log[1].estimated_cost == 0.0


class TestCacheStatistics:
    """Test cache statistics and metrics."""

    def test_cache_stats_empty(self, monkeypatch):
        """Cache stats work with no requests."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        gateway = AIGateway()
        stats = gateway.get_cache_stats()

        assert stats["cache_size"] == 0
        assert stats["cache_hits"] == 0
        assert stats["cache_misses"] == 0
        assert stats["hit_rate_percent"] == 0.0
        assert stats["total_requests"] == 0

    def test_cache_stats_after_requests(self, monkeypatch):
        """Cache stats track hits and misses correctly."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        gateway = AIGateway()
        request = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"test": "data"},
        )

        with patch.object(gateway, "_call_claude") as mock_call:
            mock_response = Mock()
            mock_response.content = [Mock(text="Test response")]
            mock_response.usage.input_tokens = 100
            mock_response.usage.output_tokens = 200
            mock_call.return_value = mock_response

            # 1 cache miss
            gateway.generate(request)
            # 3 cache hits
            gateway.generate(request)
            gateway.generate(request)
            gateway.generate(request)

        stats = gateway.get_cache_stats()

        assert stats["cache_size"] == 1
        assert stats["cache_hits"] == 3
        assert stats["cache_misses"] == 1
        assert stats["hit_rate_percent"] == 75.0  # 3/4 = 75%
        assert stats["total_requests"] == 4


class TestUsageSummary:
    """Test usage summary statistics."""

    def test_usage_summary_empty(self):
        """Usage summary works with no requests."""
        gateway = AIGateway()
        summary = gateway.get_usage_summary()

        assert summary["total_requests"] == 0
        assert summary["total_cost_usd"] == 0.0
        assert summary["total_tokens"] == 0

    def test_usage_summary_aggregates_correctly(self, monkeypatch):
        """Usage summary aggregates costs and tokens."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        gateway = AIGateway()
        request = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"test": "data"},
        )

        with patch.object(gateway, "_call_claude") as mock_call:
            mock_response = Mock()
            mock_response.content = [Mock(text="Test response")]
            mock_response.usage.input_tokens = 100
            mock_response.usage.output_tokens = 200
            mock_call.return_value = mock_response

            # 1 API call + 2 cache hits
            gateway.generate(request)
            gateway.generate(request)
            gateway.generate(request)

        summary = gateway.get_usage_summary()

        assert summary["total_requests"] == 3
        assert summary["cached_requests"] == 2
        assert summary["total_tokens"] == 300 * 3  # (100 + 200) * 3
        assert summary["avg_tokens_per_request"] == 300


class TestLegacyWrapper:
    """Test backward compatibility with legacy LLMClient."""

    def test_legacy_client_uses_gateway(self, monkeypatch):
        """Legacy LLMClient routes through AIGateway."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        from backend.services.ai_gateway import LLMClient

        client = LLMClient()

        with patch.object(client.gateway, "_call_claude") as mock_call:
            mock_response = Mock()
            mock_response.content = [Mock(text="Legacy response")]
            mock_response.usage.input_tokens = 50
            mock_response.usage.output_tokens = 100
            mock_call.return_value = mock_response

            response = client.generate("Test prompt")

            assert response == "Legacy response"
            assert mock_call.call_count == 1


class TestErrorHandling:
    """Test error handling and exceptions."""

    def test_missing_api_key_raises_error(self, monkeypatch):
        """Missing ANTHROPIC_API_KEY raises LLMTransportError."""
        # Delete API key and reinitialize config
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        from core.config import reset_config, initialize_config
        reset_config()
        initialize_config()

        with pytest.raises(LLMTransportError) as exc_info:
            AIGateway()

        assert "ANTHROPIC_API_KEY not configured" in str(exc_info.value)

    def test_api_error_propagates(self, monkeypatch):
        """Claude API errors propagate as LLMTransportError."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        gateway = AIGateway()
        request = AIRequest(
            agent="KAITO",
            task_type="analysis",
            input_data={"test": "data"},
        )

        from anthropic import APIError

        with patch.object(gateway, "_call_claude") as mock_call:
            mock_call.side_effect = LLMTransportError("API failure")

            with pytest.raises(LLMTransportError) as exc_info:
                gateway.generate(request)

            assert "API failure" in str(exc_info.value)
