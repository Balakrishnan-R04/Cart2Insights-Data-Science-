# Cart2Insights – Tamil Nadu E-Commerce Analytics

## Dataset disclosure
The nine-table dataset included in `data/raw/` is **synthetically generated for educational demonstration**. It models a fictional Tamil Nadu e-commerce marketplace across Chennai, Coimbatore, Madurai, Tiruchirappalli, Salem, Tiruppur, Erode, Vellore, Thanjavur, Thoothukudi, Dindigul and Kanchipuram. These are not real customer or company records and must not be presented as official Tamil Nadu e-commerce statistics. Currency is INR (₹).

It contains approximately 6,500 orders, 1,200 customers, 55 sellers and 260 products. See `data_dictionary.csv` for column definitions.

## Run in VS Code
Python 3.10+ recommended.
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run_pipeline.py
streamlit run app.py
```

## Optional MySQL
1. Start MySQL Server and create database `cart2insights_india`.
2. Copy `.env.example` to `.env` and enter your local credentials.
3. Run `python load_to_mysql.py`.
4. Run the example queries in `sql/schema_and_queries.sql` using MySQL Workbench.
Never share your `.env` or database password.

## Pipeline and analysis
- Loads and cleans the nine CSV tables; produces a data-quality profile.
- Builds order-level and item-level analytical tables.
- Engineers order value, delivery duration and on-time/delayed status.
- Runs Welch independent t-test (review score by delivery status), one-way ANOVA (item value by category), and chi-square (payment method vs order status).
- Streamlit dashboard covers Tamil Nadu city performance, monthly order value, payment methods, product categories, delivery and seller performance.

Statistical findings describe only the generated sample and do not prove causation. For real-world research claims, replace the generated data with a properly licensed real dataset and cite its publisher.
