# 🚀 DevPulse AI
### GitHub Repository Intelligence & Health Analytics Platform

DevPulse AI is a Python-based analytics platform that collects public GitHub repository data and transforms it into meaningful insights through an interactive dashboard.

It helps users explore repository activity, contributor contributions, commit trends, issue resolution, pull request performance, and experimental repository health indicators.

[![DevPulse AI CI](https://github.com/NayanKachave/devpulse-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/NayanKachave/devpulse-ai/actions/workflows/ci.yml)

## ✨ Features

- **Repository Analysis:** Analyze public GitHub repositories using their URLs.
- **Repository Health Score:** Calculate an experimental health score using activity, issue closure, PR merge, and contributor indicators.
- **Contributor Analytics:** Explore contributor activity and contribution distribution.
- **Commit Analytics:** Analyze monthly commit activity and top contributors.
- **Issue Intelligence:** Track open and closed issues and average resolution time.
- **Pull Request Intelligence:** Analyze PR status, merge activity, and average merge time.
- **Repository Comparison:** Compare multiple repositories using collected metrics.
- **Interactive Dashboard:** Explore insights through Streamlit and Plotly visualizations.
- **API Error Handling:** Handle common GitHub API errors, including authentication, access restrictions, missing repositories, and rate limits.

## 📸 Project Screenshots

### Repository Dashboard
![DevPulse AI Dashboard](screenshots/dashboard.png)

### Repository Comparison
![Flask vs Django Comparison](screenshots/comparison.png)

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| GitHub REST API | Repository data collection |
| Requests | API communication |
| Pandas & NumPy | Data processing and analysis |
| Streamlit | Interactive dashboard |
| Plotly & Matplotlib | Data visualization |
| Pytest | Automated testing |
| Ruff | Code quality checks |
| GitHub Actions | Continuous integration |

## 📁 Project Structure

```text
devpulse-ai/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── app/
│   └── dashboard.py
│
├── src/
│   ├── github_client.py
│   ├── data_collection.py
│   ├── preprocessing.py
│   └── metrics.py
│
├── data/
├── notebooks/
│
├── tests/
│   ├── test_github_client.py
│   ├── test_metrics.py
│   └── test_data_collection.py
│
├── run_data_collection.py
├── run_preprocessing.py
├── run_metrics_analysis.py
├── requirements.txt
├── .gitignore
├── README.md
└── LICENSE
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/NayanKachave/devpulse-ai.git
cd devpulse-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
pip install ruff
```

### 4. Configure GitHub API access (Optional)

Create a `.env` file in the project root:

```env
GITHUB_TOKEN=your_github_token
```

A token can help with authenticated API rate limits. Never commit your `.env` file or expose your token publicly.

### 5. Run the dashboard

```bash
streamlit run app/dashboard.py
```

Open the local URL displayed in your terminal.

## 📊 Analytics & Methodology

DevPulse AI analyzes collected repository data to generate indicators such as:

- Commit activity and author distribution.
- Issue closure and resolution trends.
- Pull request merge activity.
- Contributor contribution distribution.
- Comparative repository metrics.

### Experimental Repository Health Score

The health score is a heuristic indicator based on four components:

| Component | Maximum Weight |
|---|---:|
| Commit Activity | 30 |
| Issue Closure | 25 |
| Pull Request Merge | 25 |
| Contributor Diversity | 20 |
| **Total** | **100** |

**Important:** This is an experimental project-defined score, not an official GitHub metric or a definitive measure of software quality.

## 🔬 Data Scope & Limitations

- Data collection uses paginated GitHub API requests with configurable limits.
- The collected records represent a sample and may not include the complete repository history.
- Commit analytics are based on collected commits.
- Contributor API contributions are commit-oriented and do not represent every type of engineering activity.
- Pull request merge rate is calculated from the sampled pull requests.
- Missing data can affect individual health score components.

Results should therefore be interpreted within the displayed collection scope.

## 🧪 Testing & Code Quality

Run automated tests:

```bash
python -m pytest -v
```

Run Ruff checks:

```bash
ruff check .
```

The project uses GitHub Actions to automatically run code quality checks and Python tests on pushes and pull requests targeting `main`.

## 🎯 Project Goals

DevPulse AI is being developed to explore:

- GitHub API integration.
- Data collection and preprocessing.
- Practical data analytics.
- Interactive data visualization.
- Automated testing and continuous integration.
- Maintainable Python project architecture.

## 👨‍💻 Author

**Nayan Kachave**

B.Tech Computer Science Engineering

GitHub: [@NayanKachave](https://github.com/NayanKachave)

LinkedIn: [Connect with me](https://linkedin.com/in/nayan-kachave-a11696375)

---

⭐ If you find this project interesting, consider starring the repository!

**Built with Python, curiosity, and a passion for data.**