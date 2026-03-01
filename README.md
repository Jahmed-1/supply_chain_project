Problem & Motivation

Many small and mid-sized companies collect sales data but lack a structured system to analyze it.
Without proper database design and reporting queries, it becomes difficult to answer basic business questions such as:
How is revenue trending month over month?
Which products generate the most revenue?
Which categories drive overall performance?
This project addresses that gap by designing a structured supply chain database and using SQL to extract meaningful business insights.

Project Overview

This project:
Designs a relational database schema in PostgreSQL
Generates scalable synthetic sales data using Python (no external datasets)
Loads the generated data directly into the database
Performs analytical SQL queries to answer real business questions
Improves performance using indexes
The focus is not just on storing data, but on analyzing it effectively.

Database Design

Core Tables
suppliers
products
purchase_orders
sales

Key Design Decisions

Primary and foreign keys with ON DELETE CASCADE
Financial precision using NUMERIC(10,2)
Data validation with CHECK constraints
Indexes on foreign keys and date columns for faster queries
The schema is structured to reflect realistic supply chain relationships.

Data Generation (Python)

Instead of using Kaggle or static CSV files, a Python-based data generator was built.

The script:

Creates realistic products and categories
Simulates multi-month sales transactions
Generates varying prices and quantities
Loads data directly into PostgreSQL

This approach makes the dataset:
Scalable
Reproducible
Suitable for testing analytical queries

Business Analysis Implemented
The current analysis includes:
Monthly revenue and units sold trend
Top 10 products by total revenue
Revenue breakdown by product category

These queries demonstrate:

JOIN operations
Aggregations and GROUP BY
Revenue calculations
Performance-aware SQL

Tools Used

PostgreSQL
Python
psycopg2
Git & GitHub
How to Run
Execute schema.sql
Run the Python data generation script
Execute indexes.sql
Run queries from analysis_queries.sql

Focus

This project is designed to demonstrate practical SQL skills for data analysis roles, supported by automated data generation using Python.