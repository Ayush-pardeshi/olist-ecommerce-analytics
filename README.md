# Olist E-Commerce Analytics

An end-to-end e-commerce analytics portfolio project using **Python, MySQL, Power BI, and a local AI assistant**. This project analyzes sales performance, customer behavior, delivery operations, product categories, and customer reviews using the Olist Brazilian E-Commerce Public Dataset.

## Project Overview

The goal is to transform raw e-commerce data into actionable business insights through a reproducible analytics workflow involving data cleaning, SQL analysis, customer segmentation, interactive dashboards, and AI-assisted business explanations.

## Technology Stack

- **Python:** Data loading, cleaning, analysis, RFM analysis, and customer segmentation.
- **Pandas & NumPy:** Data manipulation and numerical analysis.
- **MySQL:** Relational data storage and SQL-based business analysis.
- **Power BI:** Interactive business intelligence dashboard.
- **DAX & Power Query:** Data modeling, measures, and transformations.
- **Scikit-learn:** K-Means customer segmentation.
- **Ollama & Qwen 2.5 (0.5B):** Local language model for general business explanations.

## Project Architecture

```text
Raw Olist Dataset
       |
       v
Python Data Cleaning
       |
       v
Cleaned CSV Files
       |
       +----------------------+
       |                      |
       v                      v
     MySQL                 Power BI
       |                      |
       v                      v
SQL Business Analysis   Interactive Dashboard
       |
       v
Customer & Sales Insights
       |
       v
Python Analytics Engine
       |
       v
Structured Analytics Results (JSON)
       |
       v
Local AI Analytics Assistant
       |
       +--------------------------+
       |                          |
       v                          v
Python Rule-Based Answers    Ollama + Qwen
(Recognized Questions)      (General Business Explanations)
```

## Repository Structure

```text
olist-ecommerce-analytics/
|
|-- AI_Assistant/
|   |-- assistant.py
|   |-- analytics_engine.py
|   |-- analytics_results.json
|
|-- Ecommerce_Analytics_Dashboard.pbip
|-- Ecommerce_Analytics_Dashboard.Report/
|-- Ecommerce_Analytics_Dashboard.SemanticModel/
|
|-- Python/
|   |-- load_data.py
|   |-- rfm_analysis.py
|   |-- kmeans_segmentation.py
|
|-- SQL/
|   |-- README.md
|   |-- import_olist.py
|   |-- test_connection.py
|   |-- analysis/
|       |-- 01_sales_and_orders.sql
|       |-- 02_delivery_analysis.sql
|       |-- 03_customer_analysis.sql
|       |-- 04_products_and_reviews.sql
|
|-- screenshots/
|   |-- dashboard_overview.png
|   |-- detailed_analysis.png
|   |-- ollama_model.png
|   |-- ai_assistant_revenue.png
|   |-- ai_assistant_delivery_insights.png
|   |-- ai_assistant_qwen_insight.png
|
|-- requirements.txt
|-- .gitignore
|-- README.md
```

## Dataset

This project uses the **Olist Brazilian E-Commerce Public Dataset**.

The raw dataset is not included in this repository because of its size and to keep the repository focused on source code and project deliverables.

Download the dataset from Kaggle:

[Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

Extract the CSV files into the project's `Dataset/` directory, retaining their original filenames.

The Python cleaning and SQL import scripts expect the source files to be available locally.

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/Ayush-pardeshi/olist-ecommerce-analytics.git
cd olist-ecommerce-analytics
```

### 2. Install Python dependencies

Python 3 and pip are required.

```bash
py -m pip install -r requirements.txt
```

### 3. Prepare the dataset

Create a `Dataset` directory and place the downloaded Olist CSV files inside it.

### 4. Run Python data preparation

```bash
py Python/load_data.py
```

This script loads the source data, performs cleaning and preparation, and exports cleaned CSV files into `cleaned_data/`.

### 5. Run customer analysis

```bash
py Python/rfm_analysis.py
```

This performs RFM-based customer analysis and generates customer-level analysis outputs.

### 6. Run K-Means segmentation

```bash
py Python/kmeans_segmentation.py
```

This applies K-Means clustering to customer data to identify behavioral segments.

## MySQL Analysis

MySQL Server must be installed and running.

The SQL scripts use the `olist_ecommerce` database.

First, test the database connection:

```bash
py SQL/test_connection.py
```

Then import the source dataset:

```bash
py SQL/import_olist.py
```

**Important:** The import script drops and recreates its target tables before importing the data. Do not run it against a database containing data you need to preserve.

The SQL analysis scripts cover:

| Script | Analysis |
|---|---|
| `01_sales_and_orders.sql` | Sales, revenue, orders, and average order value |
| `02_delivery_analysis.sql` | Delivery performance and delays |
| `03_customer_analysis.sql` | Customer activity and repeat purchasing |
| `04_products_and_reviews.sql` | Product categories and customer reviews |

See `SQL/README.md` for additional SQL instructions.

## Power BI Dashboard

The project includes an interactive Power BI dashboard provided as a **Power BI Project (PBIP)** with its report and semantic model source files.

### E-Commerce Performance Dashboard – Overview

The overview page presents key business performance indicators, sales trends, order status, category revenue, and revenue by state.

![Dashboard Overview](screenshots/dashboard_overview.png)

### Detailed Analysis

The detailed analysis page explores payment methods, customer reviews, RFM segments, K-Means customer clusters, purchase types, and delivery performance.

![Detailed Analysis](screenshots/detailed_analysis.png)

### Open the Dashboard

Open `Ecommerce_Analytics_Dashboard.pbip` using Power BI Desktop.

The cleaned CSV files generated by the Python pipeline are required for the data model. If the project is opened on another computer, update the relevant data-source paths and refresh the model.

The binary `.pbix` file and local Power BI cache files are intentionally excluded from this repository.

## AI Analytics Assistant

The project includes a command-line analytics assistant that combines Python-based analytical results with a locally running language model.

### Technology

- **Python Analytics Engine:** Calculates business metrics and saves structured results in JSON format.
- **Python Rule-Based Logic:** Handles recognized analytical questions using predefined logic.
- **Ollama:** Runs the language model locally.
- **Qwen 2.5 (0.5B):** Generates natural-language explanations for general business questions.

### How to Run

Ollama must be installed and running.

**1. Download the Qwen model**

```cmd
ollama pull qwen2.5:0.5b
```

**2. Verify the installed model**

```cmd
ollama list
```

**3. Generate analytical results**

Run the analytics engine:

```cmd
py AI_Assistant\analytics_engine.py
```

This calculates the analytical results and saves them to `AI_Assistant/analytics_results.json`.

**4. Start the assistant**

```cmd
py AI_Assistant\assistant.py
```

The assistant uses the local Ollama API at `http://localhost:11434/api/chat` when a question requires a general business explanation.

Type `exit` to close the assistant.

### Example Questions

- What is the total revenue?
- What is the average order value?
- What is the on-time delivery rate?
- What is the average review score?
- Explain how late deliveries affect customer satisfaction and suggest ways to improve delivery performance.
- Explain the trade-offs between offering free shipping and faster delivery.

### Screenshots

**1. Ollama Model Verification**

![Ollama model verification](screenshots/ollama_model.png)

**2. AI Assistant – Revenue Analysis**

![AI assistant revenue analysis](screenshots/ai_assistant_revenue.png)

**3. Python-Based Delivery Analysis**

![AI assistant delivery analysis](screenshots/ai_assistant_delivery_insights.png)

**4. Qwen-Generated Business Insight**

![Qwen-generated business insight](screenshots/ai_assistant_qwen_insight.png)

### How It Works

The analytics engine calculates project metrics and stores them in a JSON file. The assistant first uses predefined Python logic to answer recognized analytical questions using these results.

When a question does not match the predefined analytical logic, the assistant uses Ollama with Qwen to generate a general business explanation.

This separates calculated analytical findings from AI-generated explanations.

**No paid OpenAI API key is required.** The language model runs locally, so available hardware and memory can affect performance.

## Key Analytical Findings

The following are selected results from the project's analysis:

| Metric | Result |
|---|---:|
| Total orders | 99,441 |
| Payment revenue | R$16,008,872.12 |
| Average order value | R$160.99 |
| Delivered orders | 96,478 |
| Average delivery time | 12.56 days |
| On-time delivery rate | 91.89% |
| Late delivery rate | 8.11% |
| Registered unique customers | 96,096 |
| Delivered unique customers | 93,358 |
| One-time customers | 90,557 |
| Repeat customers | 2,801 |
| Average review score | 4.09 |

### Customer Segmentation

RFM analysis identifies customer groups based on recency, frequency, and monetary value.

Selected RFM segments:

| Segment | Customers |
|---|---:|
| Need Attention | 29,768 |
| Hibernating | 29,258 |
| Recent Customers | 18,106 |
| Big Spenders | 14,517 |
| Potential Loyalists | 1,176 |
| At Risk | 493 |
| Champions | 33 |
| Loyal Customers | 6 |

K-Means clustering is also used to identify distinct customer behavior and spending patterns.

### Methodology Notes

- The on-time and late delivery percentages use 96,470 delivered orders with valid delivery date fields as the denominator. Eight delivered orders with missing or invalid delivery dates are excluded.
- Customer purchase-type figures are based on 93,358 unique delivered customers.
- RFM segments and SQL customer counts may use different analysis cohorts. They should not be treated as interchangeable.
- Revenue figures depend on the metric and filtering logic used in each analysis.

## Limitations

- Raw and cleaned datasets are not included in the repository.
- Local Python, MySQL, Power BI Desktop, and Ollama installations are needed for the complete workflow.
- The AI assistant explains calculated results; it does not independently validate the underlying business data.
- Dashboard data-source paths may need to be updated when running the project on another machine.
- General business explanations generated by the local language model may require human review.

## Future Improvements

- Automate the complete data preparation and analysis pipeline.
- Add more customer retention and cohort analysis.
- Improve dashboard refresh and deployment automation.
- Expand automated data-quality checks.
- Add additional business-focused questions to the AI assistant.

## Author

**Ayush Pardeshi**

GitHub: [Ayush-pardeshi](https://github.com/Ayush-pardeshi)