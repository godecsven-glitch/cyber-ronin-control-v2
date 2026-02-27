"""AI Gateway - Cost-controlled LLM routing with caching and observability.

Centralized AI request handler with:
- Agent-aware Claude model routing (Haiku → Sonnet → Opus tiers)
- Token caps enforcement per task type
- Hash-based request caching (cost reduction)
- Structured usage logging (observability)

Architecture:
- 70% Haiku (fast, cheap classification/routing)
- 25% Sonnet (structured generation, documents)
- <5% Opus (deep reasoning, escalation only)
"""

import hashlib
import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

import anthropic
from anthropic import APIError, APITimeoutError

from core.config import get_config
from core.exceptions import LLMTransportError

logger = logging.getLogger(__name__)


# ============================================================================
# MODEL TIER DEFINITIONS
# ============================================================================

class ModelTier(Enum):
    """Claude model tiers for cost optimization."""
    HAIKU = "claude-haiku-4-20250514"  # Fast, cheap - classification, routing
    SONNET = "claude-sonnet-4-20250514"  # Balanced - structured generation
    OPUS = "claude-opus-4-20250514"  # Expensive - deep reasoning only


# Agent → Default Model Mapping
AGENT_MODEL_MAP = {
    "SHOGUN": ModelTier.HAIKU,  # Orchestration, routing
    "KAITO": ModelTier.SONNET,  # Technical infrastructure
    "HANA": ModelTier.SONNET,  # Creative content
    "RYU": ModelTier.SONNET,  # Logistics (can downgrade to Haiku for simple tasks)
    "AKIRA": ModelTier.SONNET,  # Budget analysis
    "AIKO": ModelTier.SONNET,  # Risk assessment
}


# Task Type → Token Cap Mapping
TOKEN_LIMITS = {
    "classification": 500,
    "validation": 500,
    "routing": 500,
    "section_generation": 1500,
    "document_generation": 3000,
    "analysis": 3000,
    "reasoning": 4000,
    "default": 2000,
}


# Model → Cost per 1M tokens (input / output)
MODEL_COSTS = {
    ModelTier.HAIKU: (0.25, 1.25),  # $0.25 in, $1.25 out per 1M tokens
    ModelTier.SONNET: (3.00, 15.00),  # $3.00 in, $15.00 out per 1M tokens
    ModelTier.OPUS: (15.00, 75.00),  # $15.00 in, $75.00 out per 1M tokens
}


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class AIRequest:
    """Structured AI request."""
    agent: str
    task_type: str
    input_data: dict[str, Any]
    complexity: str = "normal"  # "low", "normal", "high"
    escalation_level: int = 0  # 0 = first attempt, 1+ = escalated
    temperature: float = 0.3
    force_model: Optional[ModelTier] = None  # Override routing


@dataclass
class AIResponse:
    """Structured AI response with metadata."""
    content: str
    model_used: str
    tokens_input: int
    tokens_output: int
    estimated_cost: float
    from_cache: bool
    execution_time_ms: int
    request_hash: str


@dataclass
class CacheEntry:
    """Cached LLM response."""
    input_hash: str
    agent: str
    model: str
    response_content: str
    tokens_input: int
    tokens_output: int
    created_at: str
    hit_count: int = 0


@dataclass
class UsageLogEntry:
    """LLM usage log entry."""
    timestamp: str
    agent: str
    task_type: str
    model: str
    tokens_input: int
    tokens_output: int
    estimated_cost: float
    from_cache: bool
    execution_time_ms: int
    request_hash: str


# ============================================================================
# AI GATEWAY
# ============================================================================

class AIGateway:
    """
    Centralized AI request gateway with cost controls.

    Features:
    - Agent-aware model routing
    - Token caps enforcement
    - Hash-based caching
    - Usage logging
    - Automatic escalation handling
    """

    def __init__(self):
        """Initialize gateway with Claude client and cache."""
        config = get_config()
        api_key = config.anthropic_api_key
        if not api_key:
            raise LLMTransportError("ANTHROPIC_API_KEY not configured")

        self.client = anthropic.Anthropic(api_key=api_key)
        self.timeout = 60.0
        self.max_retries = 3

        # In-memory cache (MVP - can be Redis/Firestore later)
        self._cache: dict[str, CacheEntry] = {}
        self._cache_hits = 0
        self._cache_misses = 0

        # Usage log (in-memory for MVP)
        self._usage_log: list[UsageLogEntry] = []

    def generate(self, request: AIRequest) -> AIResponse:
        """
        Generate AI response with intelligent routing and caching.

        Args:
            request: Structured AI request

        Returns:
            AI response with metadata

        Raises:
            LLMTransportError: If generation fails
        """
        start_time = time.time()

        # 1. Determine model to use
        model = self._select_model(request)

        # 2. Determine token limit
        token_limit = self._get_token_limit(request.task_type)

        # 3. Build prompt from input data
        prompt = self._build_prompt(request)

        # 4. Compute request hash for caching
        request_hash = self._compute_hash(request)

        # 5. Check cache
        cached = self._get_from_cache(request_hash)
        if cached:
            execution_time_ms = int((time.time() - start_time) * 1000)
            logger.info(
                f"Cache HIT for {request.agent}/{request.task_type}",
                extra={
                    "agent": request.agent,
                    "task_type": request.task_type,
                    "request_hash": request_hash,
                },
            )

            response = AIResponse(
                content=cached.response_content,
                model_used=cached.model,
                tokens_input=cached.tokens_input,
                tokens_output=cached.tokens_output,
                estimated_cost=0.0,  # Cache hit = $0
                from_cache=True,
                execution_time_ms=execution_time_ms,
                request_hash=request_hash,
            )

            self._log_usage(request, response)
            return response

        # 6. Cache MISS - call Claude API
        logger.info(
            f"Cache MISS for {request.agent}/{request.task_type} - calling {model.value}",
            extra={
                "agent": request.agent,
                "task_type": request.task_type,
                "model": model.value,
                "token_limit": token_limit,
            },
        )

        raw_response = self._call_claude(
            model=model.value,
            prompt=prompt,
            max_tokens=token_limit,
            temperature=request.temperature,
        )

        # 7. Extract token usage and compute cost
        tokens_input = raw_response.usage.input_tokens
        tokens_output = raw_response.usage.output_tokens
        estimated_cost = self._estimate_cost(model, tokens_input, tokens_output)

        content = raw_response.content[0].text

        execution_time_ms = int((time.time() - start_time) * 1000)

        # 8. Store in cache
        self._store_in_cache(
            request_hash=request_hash,
            agent=request.agent,
            model=model.value,
            content=content,
            tokens_input=tokens_input,
            tokens_output=tokens_output,
        )

        # 9. Build response
        response = AIResponse(
            content=content,
            model_used=model.value,
            tokens_input=tokens_input,
            tokens_output=tokens_output,
            estimated_cost=estimated_cost,
            from_cache=False,
            execution_time_ms=execution_time_ms,
            request_hash=request_hash,
        )

        # 10. Log usage
        self._log_usage(request, response)

        return response

    def _select_model(self, request: AIRequest) -> ModelTier:
        """
        Select appropriate Claude model based on agent and complexity.

        Routing logic:
        - Force model if specified
        - Escalate to Opus if escalation_level >= 1
        - Downgrade to Haiku if complexity == "low"
        - Use agent default otherwise
        """
        # Force model override
        if request.force_model:
            return request.force_model

        # Escalation handling
        if request.escalation_level >= 1:
            logger.warning(
                f"Escalating {request.agent} to Opus (escalation_level={request.escalation_level})"
            )
            return ModelTier.OPUS

        # Complexity-based downgrade
        if request.complexity == "low":
            # Use Haiku for simple tasks
            return ModelTier.HAIKU

        # Agent default
        return AGENT_MODEL_MAP.get(request.agent, ModelTier.SONNET)

    def _get_token_limit(self, task_type: str) -> int:
        """Get token limit for task type."""
        return TOKEN_LIMITS.get(task_type, TOKEN_LIMITS["default"])

    def _build_prompt(self, request: AIRequest) -> str:
        """
        Build prompt from structured input data.

        For MVP: JSON serialization of input_data.
        Future: Template-based prompt construction.
        """
        return json.dumps(request.input_data, indent=2)

    def _compute_hash(self, request: AIRequest) -> str:
        """
        Compute SHA256 hash of request for caching.

        Hash includes:
        - agent
        - task_type
        - input_data (sorted keys for consistency)
        - temperature
        """
        hash_input = {
            "agent": request.agent,
            "task_type": request.task_type,
            "input_data": request.input_data,
            "temperature": request.temperature,
        }
        hash_string = json.dumps(hash_input, sort_keys=True)
        return hashlib.sha256(hash_string.encode()).hexdigest()

    def _get_from_cache(self, request_hash: str) -> Optional[CacheEntry]:
        """Retrieve cached response if exists."""
        if request_hash in self._cache:
            entry = self._cache[request_hash]
            entry.hit_count += 1
            self._cache_hits += 1
            return entry

        self._cache_misses += 1
        return None

    def _store_in_cache(
        self,
        request_hash: str,
        agent: str,
        model: str,
        content: str,
        tokens_input: int,
        tokens_output: int,
    ) -> None:
        """Store response in cache."""
        entry = CacheEntry(
            input_hash=request_hash,
            agent=agent,
            model=model,
            response_content=content,
            tokens_input=tokens_input,
            tokens_output=tokens_output,
            created_at=datetime.now(timezone.utc).isoformat(),
            hit_count=0,
        )
        self._cache[request_hash] = entry

        logger.debug(
            f"Stored in cache: {request_hash[:8]}... (cache size: {len(self._cache)})"
        )

    def _call_claude(
        self,
        model: str,
        prompt: str,
        max_tokens: int,
        temperature: float,
    ) -> anthropic.types.Message:
        """
        Call Claude API with retry logic.

        Returns raw Anthropic Message object.
        """
        last_error: Optional[Exception] = None

        for attempt in range(self.max_retries):
            try:
                response = self.client.messages.create(
                    model=model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    timeout=self.timeout,
                    messages=[{"role": "user", "content": prompt}],
                )

                if not response.content:
                    raise LLMTransportError("Empty response from Claude API")

                return response

            except APITimeoutError as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                continue

            except APIError as e:
                status_code = getattr(e, "status_code", None)

                if status_code and status_code >= 500 and attempt < self.max_retries - 1:
                    last_error = e
                    time.sleep(2 ** attempt)
                    continue

                raise LLMTransportError(
                    f"Claude API error: {str(e)}",
                    status_code=status_code,
                    retry_count=attempt + 1,
                ) from e

            except Exception as e:
                raise LLMTransportError(
                    f"Unexpected error during LLM call: {str(e)}",
                    retry_count=attempt + 1,
                ) from e

        raise LLMTransportError(
            f"Max retries ({self.max_retries}) exceeded",
            retry_count=self.max_retries,
        ) from last_error

    def _estimate_cost(
        self, model: ModelTier, tokens_input: int, tokens_output: int
    ) -> float:
        """
        Estimate cost based on model and token usage.

        Returns cost in USD.
        """
        cost_in, cost_out = MODEL_COSTS[model]

        cost_input = (tokens_input / 1_000_000) * cost_in
        cost_output = (tokens_output / 1_000_000) * cost_out

        return cost_input + cost_output

    def _log_usage(self, request: AIRequest, response: AIResponse) -> None:
        """Log usage for observability."""
        entry = UsageLogEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            agent=request.agent,
            task_type=request.task_type,
            model=response.model_used,
            tokens_input=response.tokens_input,
            tokens_output=response.tokens_output,
            estimated_cost=response.estimated_cost,
            from_cache=response.from_cache,
            execution_time_ms=response.execution_time_ms,
            request_hash=response.request_hash,
        )
        self._usage_log.append(entry)

        logger.info(
            "LLM request completed",
            extra={
                "agent": request.agent,
                "task_type": request.task_type,
                "model": response.model_used,
                "tokens_input": response.tokens_input,
                "tokens_output": response.tokens_output,
                "cost": f"${response.estimated_cost:.4f}",
                "from_cache": response.from_cache,
                "execution_time_ms": response.execution_time_ms,
            },
        )

    def get_cache_stats(self) -> dict[str, Any]:
        """Get cache statistics."""
        total_requests = self._cache_hits + self._cache_misses
        hit_rate = (
            (self._cache_hits / total_requests * 100) if total_requests > 0 else 0.0
        )

        return {
            "cache_size": len(self._cache),
            "cache_hits": self._cache_hits,
            "cache_misses": self._cache_misses,
            "hit_rate_percent": round(hit_rate, 2),
            "total_requests": total_requests,
        }

    def get_usage_summary(self) -> dict[str, Any]:
        """Get usage summary statistics."""
        if not self._usage_log:
            return {
                "total_requests": 0,
                "total_cost_usd": 0.0,
                "total_tokens": 0,
                "cache_savings": 0.0,
            }

        total_cost = sum(entry.estimated_cost for entry in self._usage_log)
        total_tokens = sum(
            entry.tokens_input + entry.tokens_output for entry in self._usage_log
        )
        cached_requests = sum(1 for entry in self._usage_log if entry.from_cache)

        return {
            "total_requests": len(self._usage_log),
            "cached_requests": cached_requests,
            "total_cost_usd": round(total_cost, 4),
            "total_tokens": total_tokens,
            "avg_tokens_per_request": round(
                total_tokens / len(self._usage_log) if self._usage_log else 0
            ),
        }

    def clear_cache(self) -> None:
        """Clear all cached responses (utility for testing)."""
        self._cache.clear()
        self._cache_hits = 0
        self._cache_misses = 0
        logger.info("Cache cleared")


# ============================================================================
# LEGACY COMPATIBILITY WRAPPER
# ============================================================================

class LLMClient:
    """
    Legacy LLMClient wrapper for backward compatibility.

    Wraps AIGateway to maintain existing API.
    """

    def __init__(
        self,
        model: str = "claude-sonnet-4-20250514",
        temperature: float = 0.3,
        max_tokens: int = 4000,
        timeout: float = 60.0,
        max_retries: int = 3,
    ):
        """Initialize with legacy parameters (mostly ignored)."""
        self.gateway = AIGateway()
        self.temperature = temperature
        logger.warning(
            "LLMClient is deprecated. Use AIGateway directly for better cost control."
        )

    def generate(self, prompt: str) -> str:
        """
        Legacy generate method.

        Routes through AIGateway with default agent/task_type.
        """
        request = AIRequest(
            agent="UNKNOWN",
            task_type="default",
            input_data={"prompt": prompt},
            temperature=self.temperature,
        )

        response = self.gateway.generate(request)
        return response.content
