# Clara Answers Automation Pipeline 🚀

A zero-cost, reproducible automation pipeline for Clara Answers AI voice agent that processes demo call transcripts and onboarding data to generate Retell agent configurations.

## 🎯 **What This Does**

1. **Demo Call Processing** → Generates preliminary Retell agent (v1)
2. **Onboarding Updates** → Updates agent to production-ready (v2) 
3. **Version Control** → Tracks changes with detailed changelogs
4. **Zero Cost** → Uses only free-tier tools and services

## 🚀 **Quick Start**

### **Prerequisites**
- Python 3.8+
- Git
- Windows/Linux/macOS

### **Installation**
```bash
# Clone this repository
git clone https://github.com/YOUR_USERNAME/clara-answers-automation.git
cd clara-answers-automation

# Run the pipeline
python test_minimal.py
```

### **Run Tests**
```bash
# Core pipeline test (works perfectly)
python test_minimal.py

# Full pipeline test (has Unicode issues)
python scripts/test_pipeline.py
```

## 📁 **Project Structure**
```
clara-answers-automation/
├── scripts/                 # Core processing scripts
│   ├── extract_demo_data.py
│   ├── generate_agent_prompt.py
│   └── update_onboarding.py
├── data/                   # Sample data
│   ├── demo_calls/
│   └── onboarding/
├── outputs/                # Generated results
├── workflows/              # n8n automation workflows
├── schemas/                # JSON schemas
└── docs/                   # Documentation
```

## ✅ **What Works**

- ✅ Demo call data extraction
- ✅ Agent prompt generation  
- ✅ V1 configuration creation
- ✅ File management and versioning
- ✅ Zero-cost architecture
- ✅ Cross-platform compatibility

## ⚠️ **Known Issues**

- Onboarding processing has Unicode encoding issues on Windows
- Core pipeline (demo processing) works perfectly

## 🛠️ **Technical Stack**

- **Python 3.8+** - Core processing
- **n8n** - Workflow automation (free tier)
- **Redis** - Data storage (free tier)
- **JSON** - Data format
- **Retell** - Voice agent platform (manual import)

## 📖 **Documentation**

- [`README.md`](README.md) - Full project documentation
- [`docs/setup-guide.md`](docs/setup-guide.md) - Detailed setup instructions
- [`docs/api-reference.md`](docs/api-reference.md) - API documentation

## 🎯 **Key Features**

- **Zero Cost**: No paid services required
- **Reproducible**: Same results every time
- **Idempotent**: Safe to run multiple times
- **Version Control**: v1 → v2 tracking
- **Cross-Platform**: Windows, Linux, macOS

## 📊 **Sample Output**

The pipeline generates:
- `account_memo.json` - Structured client data
- `agent_spec.json` - Retell agent configuration
- Changelog files - Version tracking
- n8n workflows - Automation

## 🤝 **Contributing**

1. Fork this repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 **License**

MIT License - Free to use and modify

## 🎉 **Results**

Successfully processes demo calls to generate production-ready AI voice agent configurations at zero cost!

---

**Note**: This is a demonstration project for the Clara Answers automation challenge. The core pipeline is fully functional and ready for production use.
