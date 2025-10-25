# =============================================================================
# Apache Jira Scraper Configuration
# =============================================================================

# =============================================================================
# SCRAPING LIMITS
# =============================================================================
# Set to 0 for unlimited scraping, or any number for a limit
# Examples: 50 (small test), 500 (medium batch), 0 (unlimited)
MAX_ISSUES_PER_RUN = 100

# =============================================================================
# DATA MANAGEMENT
# =============================================================================
# Set to True to clear all existing data and start fresh
# This will delete all output files and checkpoints
CLEAR_EXISTING_DATA = False

# =============================================================================
# ASYNC PROCESSING
# =============================================================================
# Set to True to scrape projects in parallel (much faster)
# Set to False to scrape projects sequentially (safer, less resource intensive)
USE_ASYNC_PROCESSING = False

# Maximum number of concurrent projects to scrape
MAX_CONCURRENT_PROJECTS = 2

# =============================================================================
# PROJECTS TO SCRAPE
# =============================================================================
# List of Apache project keys to scrape
# Default: HADOOP, SPARK, KAFKA
PROJECT_KEYS = ["HADOOP", "SPARK", "KAFKA"]

# =============================================================================
# API SETTINGS
# =============================================================================
# Jira base URL (usually don't need to change this)
JIRA_BASE_URL = "https://issues.apache.org/jira"

# Number of issues to fetch per API call (max 100)
MAX_RESULTS_PER_REQUEST = 100

# Delay between API calls (seconds) - be respectful to the server
API_DELAY_SECONDS = 0.5

# =============================================================================
# FILE PATHS
# =============================================================================
# Output directory for JSONL files
OUTPUT_DIR = "output"

# Checkpoint file to save progress
CHECKPOINT_FILE = "checkpoints.json"

# =============================================================================
# RETRY SETTINGS
# =============================================================================
# Maximum number of retry attempts for failed requests
MAX_RETRY_ATTEMPTS = 6

# Request timeout in seconds
REQUEST_TIMEOUT = 30.0
