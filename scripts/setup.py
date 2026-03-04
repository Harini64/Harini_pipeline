#!/usr/bin/env python3
"""
Setup script for Clara Answers Automation Pipeline
Installs dependencies and initializes the environment
"""

import os
import sys
import json
import subprocess
from pathlib import Path


def create_directories():
    """Create necessary directories"""
    directories = [
        "data/n8n",
        "data/redis", 
        "data/demo_calls",
        "data/onboarding",
        "data/input",
        "outputs/accounts",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {directory}")


def create_sample_data():
    """Create sample data for testing"""
    sample_demo = {
        "transcript": """
        Hi, this is Mike from Metro Fire Protection. We provide comprehensive fire safety services 
        including sprinkler systems, fire alarms, and emergency lighting. Our business hours are 
        Monday through Friday, 7 AM to 6 PM Central Time. We handle emergency calls for sprinkler leaks, 
        fire alarm activations, and system failures. You can reach our emergency line at (555) 234-5678. 
        Our office is located at 789 Safety Avenue, Chicago, IL 60601. We serve commercial clients 
        throughout the Midwest region.
        """,
        "account_id": "metro001",
        "company_name": "Metro Fire Protection"
    }
    
    sample_onboarding = {
        "transcript": """
        Let me confirm the onboarding details for Metro Fire Protection. Business hours are Monday 
        through Friday, 7 AM to 6 PM Central Time. Emergency situations include: active sprinkler leaks, 
        fire alarm activations, system failures, and any life safety concerns. Emergency calls should 
        be routed to our main emergency line at (555) 234-5678 with a 45-second transfer timeout and 
        maximum 3 retry attempts. If transfer fails, notify dispatch immediately for callback within 
        15 minutes. Non-emergency calls can go to voicemail with callback within 24 hours. 
        Important constraint: never create sprinkler jobs in ServiceTrade - these must be handled 
        manually by our dispatch team. All other job types can be created in ServiceTrade. 
        Our service address is 789 Safety Avenue, Chicago, IL 60601.
        """,
        "account_id": "metro001"
    }
    
    # Save sample demo data
    with open("data/demo_calls/metro001_demo.txt", "w") as f:
        f.write(sample_demo["transcript"])
    
    # Save sample onboarding data  
    with open("data/onboarding/metro001_onboarding.txt", "w") as f:
        f.write(sample_onboarding["transcript"])
    
    print("Created sample data files")


def create_config_files():
    """Create configuration files"""
    config = {
        "pipeline": {
            "version": "1.0.0",
            "environment": "development",
            "timezone": "America/New_York"
        },
        "paths": {
            "demo_calls": "data/demo_calls",
            "onboarding": "data/onboarding", 
            "outputs": "outputs/accounts",
            "logs": "logs"
        },
        "processing": {
            "batch_size": 10,
            "retry_attempts": 3,
            "timeout_seconds": 300
        },
        "retell": {
            "api_endpoint": "https://api.retell.ai",
            "manual_import_required": True
        },
        "asana": {
            "project_id": "1200000000000000",
            "assignee_id": "1200000000000000"
        }
    }
    
    with open("config.json", "w") as f:
        json.dump(config, f, indent=2)
    
    print("Created configuration file")


def check_dependencies():
    """Check if required dependencies are available"""
    required_modules = [
        "json", "re", "uuid", "datetime", "pathlib", 
        "copy", "typing", "subprocess", "os", "sys"
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    
    if missing:
        print(f"Missing required modules: {missing}")
        return False
    
    print("All required Python modules are available")
    return True


def setup_python_path():
    """Add scripts directory to Python path"""
    scripts_dir = Path(__file__).parent.absolute()
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    
    print(f"Added {scripts_dir} to Python path")


def create_requirements():
    """Create requirements.txt file"""
    requirements = """
# Clara Answers Pipeline Requirements
# Core Python modules (built-in) - no external dependencies required for basic operation

# Optional: For enhanced functionality (uncomment if needed)
# requests>=2.28.0          # For HTTP requests to external APIs
# python-dotenv>=0.19.0     # For environment variable management
# pydantic>=1.10.0          # For data validation (alternative to json schema)
# pandas>=1.5.0             # For data analysis and reporting
# jinja2>=3.1.0             # For advanced template rendering

# Development and testing (uncomment for development)
# pytest>=7.0.0            # For testing
# black>=22.0.0             # For code formatting
# flake8>=5.0.0             # For linting
""".strip()
    
    with open("requirements.txt", "w") as f:
        f.write(requirements)
    
    print("Created requirements.txt")


def test_extraction():
    """Test the extraction functionality"""
    try:
        sys.path.insert(0, 'scripts')
        from extract_demo_data import DemoDataExtractor
        
        extractor = DemoDataExtractor()
        test_transcript = "We are ABC Fire Protection, open Mon-Fri 9-5 Eastern."
        result = extractor.extract_from_transcript(test_transcript, "test123")
        
        if result and 'account_id' in result:
            print("✓ Demo extraction test passed")
            return True
        else:
            print("✗ Demo extraction test failed")
            return False
            
    except Exception as e:
        print(f"✗ Extraction test failed: {e}")
        return False


def test_prompt_generation():
    """Test the prompt generation functionality"""
    try:
        sys.path.insert(0, 'scripts')
        from generate_agent_prompt import AgentPromptGenerator
        
        generator = AgentPromptGenerator()
        test_account = {
            'account_id': 'test123',
            'company_name': 'Test Company',
            'version': 'v1',
            'business_hours': {'days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], 'start': '09:00', 'end': '17:00'},
            'services_supported': ['fire_protection'],
            'emergency_definition': ['fire alarm']
        }
        
        result = generator.generate_agent_spec(test_account)
        
        if result and 'system_prompt' in result:
            print("✓ Prompt generation test passed")
            return True
        else:
            print("✗ Prompt generation test failed")
            return False
            
    except Exception as e:
        print(f"✗ Prompt generation test failed: {e}")
        return False


def print_next_steps():
    """Print next steps for the user"""
    print("\n" + "="*60)
    print("SETUP COMPLETE!")
    print("="*60)
    print("\nNext steps:")
    print("1. Start n8n: docker-compose up -d")
    print("2. Access n8n: http://localhost:5678")
    print("3. Login with: clara / clara2024")
    print("4. Import workflows from /workflows/ directory")
    print("5. Place your data files in /data/demo_calls/ and /data/onboarding/")
    print("6. Run the workflows to process your data")
    print("\nFor manual Retell import:")
    print("- Copy agent specs from /outputs/accounts/*/v1/agent_spec.json")
    print("- Paste into Retell dashboard")
    print("\nFor more information, see README.md")
    print("="*60)


def main():
    """Main setup function"""
    print("Clara Answers Pipeline Setup")
    print("="*40)
    
    # Create directories
    create_directories()
    
    # Setup Python path
    setup_python_path()
    
    # Check dependencies
    if not check_dependencies():
        print("Setup failed due to missing dependencies")
        sys.exit(1)
    
    # Create configuration and sample data
    create_config_files()
    create_requirements()
    create_sample_data()
    
    # Test core functionality
    print("\nTesting core functionality...")
    extraction_ok = test_extraction()
    prompt_ok = test_prompt_generation()
    
    if extraction_ok and prompt_ok:
        print("\n✓ All tests passed!")
        print_next_steps()
    else:
        print("\n✗ Some tests failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
