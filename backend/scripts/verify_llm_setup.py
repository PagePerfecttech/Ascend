#!/usr/bin/env python
"""Verification script for LLM Integration Layer setup."""
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def check_imports():
    """Check if all required imports work."""
    print("Checking imports...")
    try:
        from app.services.llm.base_client import BaseLLMClient, LLMProvider, LLMModel
        print("✓ Base client imports OK")
        
        from app.services.llm.openai_client import OpenAIClient
        print("✓ OpenAI client imports OK")
        
        from app.services.llm.claude_client import ClaudeClient
        print("✓ Claude client imports OK")
        
        from app.services.llm.unified_client import UnifiedLLMClient
        print("✓ Unified client imports OK")
        
        from app.services.llm.prompt_engine import PromptEngine, PromptTemplate
        print("✓ Prompt engine imports OK")
        
        from app.services.llm.token_counter import TokenCounter, CostTracker
        print("✓ Token counter imports OK")
        
        from app.services.llm.cache_manager import LLMCacheManager
        print("✓ Cache manager imports OK")
        
        from app.services.llm_service import llm_service
        print("✓ LLM service imports OK")
        
        from app.routers.llm import router
        print("✓ LLM router imports OK")
        
        from app.schemas.llm import (
            LLMGenerateRequest,
            LLMGenerateResponse,
            BlogPostGenerationRequest,
        )
        print("✓ LLM schemas imports OK")
        
        return True
    except Exception as e:
        print(f"✗ Import failed: {str(e)}")
        return False


def check_configuration():
    """Check if configuration is properly set up."""
    print("\nChecking configuration...")
    try:
        from app.core.config import settings
        
        # Check LLM settings
        if settings.LLM_DEFAULT_MODEL:
            print(f"✓ Default model configured: {settings.LLM_DEFAULT_MODEL}")
        else:
            print("✗ Default model not configured")
            return False
        
        if settings.LLM_FALLBACK_MODELS:
            print(f"✓ Fallback models configured: {len(settings.LLM_FALLBACK_MODELS)} models")
        else:
            print("✗ Fallback models not configured")
            return False
        
        if settings.LLM_CACHE_TTL:
            print(f"✓ Cache TTL configured: {settings.LLM_CACHE_TTL} seconds")
        else:
            print("✗ Cache TTL not configured")
            return False
        
        print(f"✓ Max tokens: {settings.LLM_MAX_TOKENS}")
        print(f"✓ Temperature: {settings.LLM_TEMPERATURE}")
        
        return True
    except Exception as e:
        print(f"✗ Configuration check failed: {str(e)}")
        return False


def check_dependencies():
    """Check if required dependencies are installed."""
    print("\nChecking dependencies...")
    
    dependencies = {
        'openai': 'OpenAI SDK',
        'anthropic': 'Anthropic SDK',
        'tiktoken': 'Token counting',
        'redis': 'Redis client',
        'fastapi': 'FastAPI',
        'pydantic': 'Pydantic',
    }
    
    all_ok = True
    for package, description in dependencies.items():
        try:
            __import__(package)
            print(f"✓ {description} ({package}) installed")
        except ImportError:
            print(f"✗ {description} ({package}) NOT installed")
            all_ok = False
    
    return all_ok


def check_files():
    """Check if all required files exist."""
    print("\nChecking files...")
    
    files = [
        'backend/app/services/llm/__init__.py',
        'backend/app/services/llm/base_client.py',
        'backend/app/services/llm/openai_client.py',
        'backend/app/services/llm/claude_client.py',
        'backend/app/services/llm/unified_client.py',
        'backend/app/services/llm/prompt_engine.py',
        'backend/app/services/llm/token_counter.py',
        'backend/app/services/llm/cache_manager.py',
        'backend/app/services/llm_service.py',
        'backend/app/routers/llm.py',
        'backend/app/schemas/llm.py',
        'backend/tests/unit/test_llm_integration.py',
        'backend/tests/unit/test_llm_service.py',
        'backend/tests/integration/test_llm_endpoints.py',
    ]
    
    all_ok = True
    for file_path in files:
        if Path(file_path).exists():
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} NOT FOUND")
            all_ok = False
    
    return all_ok


def check_models():
    """Check if models are properly defined."""
    print("\nChecking models...")
    try:
        from app.services.llm.base_client import LLMModel
        
        models = [
            LLMModel.GPT_4,
            LLMModel.GPT_4_TURBO,
            LLMModel.GPT_3_5_TURBO,
            LLMModel.CLAUDE_3_OPUS,
            LLMModel.CLAUDE_3_SONNET,
            LLMModel.CLAUDE_3_HAIKU,
        ]
        
        print(f"✓ {len(models)} models defined")
        for model in models:
            print(f"  - {model.value}")
        
        return True
    except Exception as e:
        print(f"✗ Model check failed: {str(e)}")
        return False


def check_prompts():
    """Check if prompt templates are defined."""
    print("\nChecking prompt templates...")
    try:
        from app.services.llm.prompt_engine import PromptTemplate
        
        templates = [
            PromptTemplate.BLOG_POST_GENERATION,
            PromptTemplate.CONTENT_OPTIMIZATION,
            PromptTemplate.META_DESCRIPTION,
            PromptTemplate.TITLE_TAG,
            PromptTemplate.OUTREACH_MESSAGE,
            PromptTemplate.GUEST_POST_PITCH,
            PromptTemplate.KEYWORD_ANALYSIS,
            PromptTemplate.COMPETITOR_ANALYSIS,
            PromptTemplate.CONTENT_GAP_ANALYSIS,
            PromptTemplate.SEO_RECOMMENDATIONS,
            PromptTemplate.BRAND_VOICE_ANALYSIS,
        ]
        
        print(f"✓ {len(templates)} prompt templates defined")
        for template in templates:
            print(f"  - {template.value}")
        
        return True
    except Exception as e:
        print(f"✗ Prompt template check failed: {str(e)}")
        return False


def main():
    """Run all verification checks."""
    print("=" * 60)
    print("LLM Integration Layer Verification")
    print("=" * 60)
    
    checks = [
        ("Imports", check_imports),
        ("Configuration", check_configuration),
        ("Dependencies", check_dependencies),
        ("Files", check_files),
        ("Models", check_models),
        ("Prompts", check_prompts),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} check failed with exception: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("Verification Summary")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result for _, result in results)
    
    print("=" * 60)
    if all_passed:
        print("✓ All checks passed! LLM Integration Layer is ready.")
        return 0
    else:
        print("✗ Some checks failed. Please review the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
