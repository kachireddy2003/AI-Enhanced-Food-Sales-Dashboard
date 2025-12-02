# Food Sales Dashboard (Streamlit)

## How to run

1. Install Python 3.10+
2. Open terminal / CMD:

   ```bash
   cd food-sales-dashboard
   python -m venv venv
   venv\Scripts\activate.bat
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Put your Excel/CSV file into the `data/` folder (or use the sample already there).
   - Required columns: Region, Product, Date, Quantity, Revenue

4. Run the app:

   ```bash
   streamlit run app.py
   ```

5. Open the browser link (usually http://localhost:8501).

You can also upload your own file from the sidebar instead of using the sample.
