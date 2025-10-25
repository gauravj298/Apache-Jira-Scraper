# Apache Jira Scraper & JSONL Transformer

## 📋 Overview

This project builds a **fault-tolerant, resumable data pipeline** that scrapes public issue data from the Apache Jira instance and converts it into structured **JSONL format** suitable for LLM training, data analysis, and machine learning applications.

### ✨ Key Features

- 🚀 **High Performance**: Async processing with configurable concurrency
- 🛡️ **Fault Tolerant**: Automatic retry logic with exponential backoff
- 📊 **Resumable**: Checkpoint system allows resuming from interruptions
- 🔧 **Configurable**: Easy-to-use configuration system
- 📁 **Clean Output**: Structured JSONL format with derived metadata
- 🐍 **Python Native**: Pure Python implementation, easy to run anywhere
- 🔄 **Flexible**: Support for both sync and async processing modes

### 🎯 Use Cases

- **LLM Training**: Generate training datasets from issue discussions
- **Data Analysis**: Analyze project patterns and issue trends
- **Research**: Study software development practices and bug patterns
- **Documentation**: Create comprehensive project documentation
- **Machine Learning**: Build models for issue classification and prediction

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** (tested with Python 3.12)
- **Internet connection** for API access
- **pip** (Python package installer)

### Installation

1. **Install Python** (if not already installed):
   - **Windows**: Download from [python.org](https://www.python.org/downloads/)
   - **macOS**: `brew install python3` or download from python.org
   - **Linux**: `sudo apt install python3 python3-pip` (Ubuntu/Debian)

2. **Verify Python installation:**
   ```bash
   python --version
   pip --version
   ```

3. **Install project dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the scraper:**
   ```bash
   python scraper.py
   ```

That's it! The scraper will start collecting data from Apache Jira projects.

---

## ⚙️ Configuration

All configuration is managed through `config.py`. Here's a comprehensive overview:

### 📊 Scraping Limits
```python
# =============================================================================
# SCRAPING LIMITS
# =============================================================================
MAX_ISSUES_PER_RUN = 100  # Set to 0 for unlimited scraping
```

**Options:**
- `50` - Small test run
- `500` - Medium batch
- `1000` - Large batch
- `0` - Unlimited (scrapes everything)

### 🧹 Data Management
```python
# =============================================================================
# DATA MANAGEMENT
# =============================================================================
CLEAR_EXISTING_DATA = False  # Set to True to start fresh
```

**When to use `True`:**
- Starting a new dataset
- Testing with fresh data
- Clearing corrupted data

### 🚀 Performance Settings
```python
# =============================================================================
# ASYNC PROCESSING
# =============================================================================
USE_ASYNC_PROCESSING = True          # Enable parallel processing
MAX_CONCURRENT_PROJECTS = 2          # Number of parallel projects
```

**Performance Modes:**

**Async Mode (Recommended):**
- ✅ Much faster (2-3x speedup)
- ✅ Parallel project processing
- ✅ Better resource utilization
- ⚠️ Slightly more resource intensive

**Sync Mode (Fallback):**
- ✅ More reliable
- ✅ Lower resource usage
- ✅ Easier to debug
- ❌ Slower (sequential processing)

### 🎯 Project Selection
```python
# =============================================================================
# PROJECTS TO SCRAPE
# =============================================================================
PROJECT_KEYS = ["HADOOP", "SPARK", "KAFKA"]
```

**Popular Apache Projects:**
- `HADOOP` - Big data processing
- `SPARK` - In-memory analytics
- `KAFKA` - Stream processing
- `ZOOKEEPER` - Coordination service
- `BEAM` - Data processing model
- `HIVE` - Data warehouse software

### 🔧 API Settings
```python
# =============================================================================
# API SETTINGS
# =============================================================================
JIRA_BASE_URL = "https://issues.apache.org/jira"
MAX_RESULTS_PER_REQUEST = 100        # Issues per API call (max 100)
API_DELAY_SECONDS = 0.5              # Delay between requests
MAX_RETRY_ATTEMPTS = 6               # Retry attempts for failed requests
REQUEST_TIMEOUT = 30.0               # Request timeout in seconds
```

---

## 📁 Output Format

The scraper generates JSONL files with the following structure:

### File Organization
```
output/
├── HADOOP.jsonl    # Hadoop project issues
├── SPARK.jsonl     # Spark project issues
└── KAFKA.jsonl     # Kafka project issues
```

### Data Structure
Each line in the JSONL file contains a complete issue record:

```json
{
  "id": "HADOOP-12345",
  "project": "HADOOP",
  "title": "Issue title",
  "status": "Closed",
  "priority": "Major",
  "reporter": "John Doe",
  "assignee": "Jane Smith",
  "labels": ["bug", "performance"],
  "created": "2023-01-15T10:30:00.000+0000",
  "updated": "2023-01-20T14:45:00.000+0000",
  "description": "Issue description text...",
  "comments": [
    {
      "author": "Jane Smith",
      "created": "2023-01-16T09:15:00.000+0000",
      "body": "Comment text..."
    }
  ],
  "derived": {
    "summary": "Auto-generated summary",
    "qna": {
      "question": "What is this issue about?",
      "answer": "Auto-generated answer"
    },
    "classification": {
      "labels": ["bug", "performance"],
      "has_assignee": true
    }
  }
}
```

### Derived Fields
- **summary**: Auto-generated issue summary
- **qna**: Question-answer pairs for training
- **classification**: Structured metadata for ML

---

## 🔄 Advanced Usage

### Resume Interrupted Scraping
The scraper automatically saves progress in `checkpoints.json`. If interrupted:
1. Simply run `python scraper.py` again
2. It will resume from the last checkpoint
3. No data loss or duplication

### Custom Project Selection
```python
# In config.py - scrape only specific projects
PROJECT_KEYS = ["HADOOP", "SPARK"]  # Only these projects

# Or add more projects
PROJECT_KEYS = ["HADOOP", "SPARK", "KAFKA", "ZOOKEEPER", "BEAM"]
```

### Rate Limiting and Respect
```python
# In config.py - be respectful to the server
API_DELAY_SECONDS = 1.0              # Slower, more respectful
MAX_CONCURRENT_PROJECTS = 1          # Reduce concurrency
```

### Large-Scale Scraping
```python
# In config.py - for large datasets
MAX_ISSUES_PER_RUN = 0               # Unlimited
USE_ASYNC_PROCESSING = True          # Use async for speed
MAX_CONCURRENT_PROJECTS = 3          # Adjust based on server capacity
```

---

## 📊 Performance Tips

### Optimizing for Speed
1. **Use async mode**: `USE_ASYNC_PROCESSING = True`
2. **Increase concurrency**: `MAX_CONCURRENT_PROJECTS = 3`
3. **Reduce delays**: `API_DELAY_SECONDS = 0.1` (be respectful!)
4. **Larger batches**: `MAX_RESULTS_PER_REQUEST = 100`

### Optimizing for Reliability
1. **Use sync mode**: `USE_ASYNC_PROCESSING = False`
2. **Reduce concurrency**: `MAX_CONCURRENT_PROJECTS = 1`
3. **Increase delays**: `API_DELAY_SECONDS = 1.0`
4. **More retries**: `MAX_RETRY_ATTEMPTS = 10`

### Memory Management
- The scraper processes issues in batches
- Memory usage is minimal and constant
- Large datasets won't cause memory issues

---

## 🛠️ Troubleshooting

### Python Installation Issues

**Python not found:**
```bash
# Windows: Add Python to PATH during installation
# Or use: py -3 instead of python

# macOS: Install Xcode command line tools
xcode-select --install

# Linux: Install python3-pip
sudo apt update && sudo apt install python3 python3-pip
```

**pip not found:**
```bash
# Windows: python -m pip install -r requirements.txt
# macOS/Linux: python3 -m pip install -r requirements.txt
```

**Permission errors:**
```bash
# Use user installation
pip install --user -r requirements.txt

# Or use virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Scraper Issues

**Connection Errors:**
```python
# In config.py - reduce concurrency
MAX_CONCURRENT_PROJECTS = 1
API_DELAY_SECONDS = 2.0
```

**Rate Limiting (429 errors):**
```python
# In config.py - increase delays
API_DELAY_SECONDS = 5.0
MAX_CONCURRENT_PROJECTS = 1
```

**Memory Issues:**
```python
# In config.py - reduce batch size
MAX_RESULTS_PER_REQUEST = 50
USE_ASYNC_PROCESSING = False
```

### Debug Mode
```python
# In config.py - for debugging
MAX_ISSUES_PER_RUN = 10              # Small test run
USE_ASYNC_PROCESSING = False         # Easier to debug
API_DELAY_SECONDS = 2.0              # Slower, more visible
```

---

## 📈 Monitoring Progress

### Real-time Output
The scraper provides detailed progress information:
```
🔢 LIMIT: Scraping max 100 issues per project in this run
🚀 ASYNC MODE: Scraping 3 projects concurrently

=== Scraping HADOOP (Async) ===
[HADOOP] Total issues: 17415
[HADOOP] Wrote 100 issues (startAt=0)
[HADOOP] Reached limit of 100 issues for this run. Stopping.
```

### Checkpoint Files
Monitor `checkpoints.json` to see progress:
```json
{
  "HADOOP": { "startAt": 100 },
  "SPARK": { "startAt": 100 },
  "KAFKA": { "startAt": 100 }
}
```

### Output Files
Check the `output/` directory for generated files:
```bash
ls -la output/
# -rw-r--r-- 1 user user 2.1M HADOOP.jsonl
# -rw-r--r-- 1 user user 1.8M SPARK.jsonl
# -rw-r--r-- 1 user user 1.5M KAFKA.jsonl
```

---

## 🔒 Security and Ethics

### Rate Limiting
- Built-in delays between requests
- Respects server rate limits
- Automatic retry with backoff

### Data Usage
- Only scrapes public data
- No authentication required
- Respects robots.txt and terms of service

### Best Practices
- Use reasonable delays between requests
- Don't overwhelm the server
- Respect the Apache Foundation's resources

---

## 🤝 Contributing

### Adding New Features
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

### Reporting Issues
- Check existing issues first
- Provide detailed error messages
- Include configuration details
- Share relevant log output

---

## 🏗️ Architecture Overview

### System Design

The scraper follows a modular, fault-tolerant architecture designed for reliability and performance:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Config.py     │    │   Scraper.py    │    │  Transformer.py │
│  (Settings)     │───▶│  (Orchestrator) │───▶│  (Data Format)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Utils.py      │    │ Async_Utils.py  │
                       │  (Sync HTTP)    │    │  (Async HTTP)   │
                       └─────────────────┘    └─────────────────┘
                                │                       │
                                └───────────┬───────────┘
                                            ▼
                                    ┌─────────────────┐
                                    │  Jira REST API  │
                                    │ (Apache Server) │
                                    └─────────────────┘
```

### Design Principles

1. **Separation of Concerns**: Each module has a single responsibility
2. **Fault Tolerance**: Multiple layers of error handling and recovery
3. **Configurability**: All behavior controlled through configuration
4. **Resumability**: State persistence for long-running operations
5. **Performance**: Async processing with configurable concurrency

### Core Components

#### 1. Configuration Layer (`config.py`)
- Centralized settings management
- Environment-specific configurations
- Performance tuning parameters
- Project and API settings

#### 2. Orchestration Layer (`scraper.py`)
- Main execution logic
- Project coordination
- Checkpoint management
- Mode selection (sync/async)

#### 3. HTTP Layer (`utils.py` / `async_utils.py`)
- Request handling and retry logic
- Rate limiting and backoff strategies
- Connection management
- Error handling

#### 4. Data Processing Layer (`transformer.py`)
- JSON to JSONL conversion
- Data cleaning and normalization
- Derived field generation
- Output formatting

### Data Flow

1. **Initialization**: Load configuration and checkpoints
2. **Project Selection**: Determine which projects to scrape
3. **API Requests**: Fetch issues with pagination
4. **Data Transformation**: Convert to structured format
5. **Output Generation**: Write to JSONL files
6. **Checkpoint Update**: Save progress for resumption

---

## 🚨 Edge Cases Handled

### Network and Connectivity Issues

#### Connection Timeouts
```python
# Handled in utils.py and async_utils.py
REQUEST_TIMEOUT = 30.0  # Configurable timeout
MAX_RETRY_ATTEMPTS = 6  # Multiple retry attempts
```

**Scenarios:**
- Slow network connections
- Server overload
- DNS resolution failures
- SSL/TLS handshake issues

**Handling:**
- Exponential backoff with jitter
- Configurable timeout values
- Automatic retry with increasing delays
- Graceful degradation

#### Rate Limiting (HTTP 429)
```python
# Automatic handling in HTTP layer
if resp.status == 429:
    retry_after = resp.headers.get("Retry-After")
    wait = float(retry_after) if retry_after else default_backoff(attempt)
    await asyncio.sleep(wait)
```

**Scenarios:**
- Server rate limiting
- API quota exceeded
- Concurrent request limits

**Handling:**
- Respect `Retry-After` headers
- Exponential backoff fallback
- Automatic retry after delay
- Configurable concurrency limits

### Data Quality Issues

#### Malformed JSON Responses
```python
try:
    data = await resp.json()
except Exception as e:
    print(f"[ERROR] Malformed JSON response: {e}")
    resp.close()
    await asyncio.sleep(2)
    continue
```

**Scenarios:**
- Server returning HTML error pages
- Truncated JSON responses
- Invalid JSON formatting
- Encoding issues

**Handling:**
- JSON parsing error detection
- Response validation
- Automatic retry with backoff
- Error logging and reporting

#### Empty or Partial Data
```python
issues = data.get("issues", [])
if not issues:
    print(f"[{project_key}] No issues returned; stopping.")
    break
```

**Scenarios:**
- Empty result sets
- Partial pagination responses
- API returning null/undefined
- End of data reached

**Handling:**
- Null/empty checks
- Graceful termination
- Progress logging
- Checkpoint preservation

### System Resource Issues

#### Memory Management
```python
# Process issues in batches
MAX_RESULTS_PER_REQUEST = 100  # Configurable batch size
```

**Scenarios:**
- Large datasets causing memory issues
- Long-running processes
- Multiple concurrent operations

**Handling:**
- Batch processing
- Streaming data processing
- Configurable batch sizes
- Memory-efficient data structures

#### Disk Space
```python
# Incremental file writing
write_jsonl(items, str(out_file))  # Append mode
```

**Scenarios:**
- Insufficient disk space
- Large output files
- Concurrent file access

**Handling:**
- Incremental file writing
- Append-only operations
- Error detection and reporting
- Graceful failure handling

### Concurrency and Threading Issues

#### Async/Sync Mode Conflicts
```python
if USE_ASYNC_PROCESSING:
    asyncio.run(scrape_projects_async(cp))
else:
    # Run sync version
    for proj in PROJECT_KEYS:
        fetch_all_issues_for_project(proj, cp)
```

**Scenarios:**
- Mixed async/sync operations
- Event loop conflicts
- Resource contention

**Handling:**
- Clear mode separation
- Proper async context management
- Resource isolation
- Configurable concurrency limits

#### Connection Pool Exhaustion
```python
# Connection limits in async mode
connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
```

**Scenarios:**
- Too many concurrent connections
- Connection leaks
- Server connection limits

**Handling:**
- Connection pooling
- Configurable limits
- Proper connection cleanup
- Semaphore-based concurrency control

---

## ⚡ Optimization Decisions

### Performance Optimizations

#### 1. Async Processing Implementation
**Decision**: Implement both sync and async modes
**Reasoning**:
- Async provides 2-3x performance improvement
- Better resource utilization
- Configurable concurrency
- Fallback to sync for reliability

**Implementation**:
```python
# Async mode with semaphore control
semaphore = asyncio.Semaphore(MAX_CONCURRENT_PROJECTS)
async def scrape_with_semaphore(project_key: str):
    async with semaphore:
        await fetch_all_issues_for_project_async(session, project_key, cp)
```

#### 2. Connection Pooling
**Decision**: Use aiohttp connection pooling
**Reasoning**:
- Reduces connection overhead
- Better resource management
- Configurable connection limits
- Automatic connection reuse

**Implementation**:
```python
connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
async with aiohttp.ClientSession(connector=connector) as session:
```

#### 3. Batch Processing
**Decision**: Process issues in configurable batches
**Reasoning**:
- Memory efficiency
- Better error recovery
- Configurable performance tuning
- Reduced API call overhead

**Implementation**:
```python
MAX_RESULTS_PER_REQUEST = 100  # Configurable batch size
```

#### 4. Checkpoint System
**Decision**: Implement resumable scraping
**Reasoning**:
- Handle interruptions gracefully
- No data loss on failures
- Support for long-running operations
- Progress tracking

**Implementation**:
```python
def save_checkpoints(cp):
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as fh:
        json.dump(cp, fh, indent=2)
```

### Reliability Optimizations

#### 1. Exponential Backoff with Jitter
**Decision**: Implement sophisticated retry logic
**Reasoning**:
- Avoid thundering herd problems
- Respect server resources
- Handle transient failures
- Reduce server load

**Implementation**:
```python
def default_backoff(attempt: int, base: float=1.0, cap: float=60.0) -> float:
    exp = min(cap, base * (2 ** (attempt - 1)))
    return random.uniform(0, exp)  # Jitter
```

#### 2. Multiple Retry Strategies
**Decision**: Different handling for different error types
**Reasoning**:
- 429 (Rate Limit): Respect Retry-After headers
- 5xx (Server Error): Exponential backoff
- 4xx (Client Error): Fail fast
- Network errors: Retry with backoff

#### 3. Graceful Degradation
**Decision**: Continue processing other projects on failure
**Reasoning**:
- Maximize data collection
- Isolate failures
- Better user experience
- Partial success handling

### Configuration Optimizations

#### 1. Centralized Configuration
**Decision**: Single config file for all settings
**Reasoning**:
- Easy maintenance
- Clear separation of concerns
- Environment-specific tuning
- User-friendly customization

#### 2. Sensible Defaults
**Decision**: Provide working defaults for all settings
**Reasoning**:
- Out-of-the-box functionality
- Reduced configuration burden
- Best practices built-in
- Easy testing

---

## 🔮 Future Improvements

### Short-term Enhancements

#### 1. Enhanced Data Processing
```python
# Potential additions to transformer.py
def extract_code_snippets(description: str) -> List[str]:
    """Extract code blocks from issue descriptions"""
    pass

def classify_issue_type(issue: Dict) -> str:
    """Classify issues as bug, feature, documentation, etc."""
    pass

def extract_priority_score(issue: Dict) -> float:
    """Extract numerical priority score"""
    pass
```

#### 2. Advanced Filtering
```python
# Config additions
FILTER_BY_DATE_RANGE = True
START_DATE = "2023-01-01"
END_DATE = "2023-12-31"
FILTER_BY_LABELS = ["bug", "enhancement"]
EXCLUDE_CLOSED_ISSUES = False
```

#### 3. Data Validation
```python
# Add data quality checks
def validate_issue_data(issue: Dict) -> bool:
    """Validate issue data completeness and quality"""
    pass

def generate_data_quality_report() -> Dict:
    """Generate report on data quality metrics"""
    pass
```

### Medium-term Improvements

#### 1. Database Integration
```python
# Add database support
DATABASE_ENABLED = False
DATABASE_URL = "postgresql://user:pass@host/db"
DATABASE_BATCH_SIZE = 1000
```

#### 2. Real-time Updates
```python
# Webhook support
WEBHOOK_ENABLED = False
WEBHOOK_URL = "https://your-app.com/webhook"
INCREMENTAL_UPDATES = True
```

#### 3. Advanced Analytics
```python
# Built-in analytics
ANALYTICS_ENABLED = False
GENERATE_METRICS = True
EXPORT_STATISTICS = True
```

### Long-term Vision

#### 1. Multi-Source Support
- GitHub Issues integration
- GitLab Issues support
- Jira Cloud compatibility
- Custom API adapters

#### 2. Machine Learning Integration
- Issue classification models
- Sentiment analysis
- Duplicate detection
- Priority prediction

#### 3. Enterprise Features
- Authentication support
- Role-based access control
- Audit logging
- Compliance reporting

#### 4. Scalability Improvements
- Distributed processing
- Kubernetes deployment
- Horizontal scaling
- Load balancing

### Performance Roadmap

#### 1. Caching Layer
```python
# Redis integration
CACHE_ENABLED = False
CACHE_TTL = 3600  # 1 hour
CACHE_BACKEND = "redis"
```

#### 2. Streaming Processing
```python
# Stream processing for large datasets
STREAMING_MODE = False
CHUNK_SIZE = 10000
PARALLEL_PROCESSING = True
```

#### 3. Compression
```python
# Output compression
COMPRESS_OUTPUT = False
COMPRESSION_LEVEL = 6
FORMAT = "gzip"  # or "lz4", "zstd"
```

---

## 🙏 Acknowledgments

- **Apache Software Foundation** for providing the Jira instance
- **aiohttp** for excellent async HTTP support
- **requests** for reliable HTTP client functionality
- **Python community** for the amazing ecosystem

---

## 📞 Support

For questions, issues, or contributions:
- Check the troubleshooting section above
- Review the configuration options
- Test with small limits first
- Be respectful of server resources

**Happy Scraping! 🚀**
