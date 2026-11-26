# Dataset setup

1. Download the Olist Brazilian E-Commerce Public Dataset from https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce.
2. Extract the archive.
3. Copy the nine CSV files listed in README.md into `data/raw/`.
4. Do not rename the CSVs. Do not edit raw files.
5. Run `python src/clean.py` from the project root.

If Kaggle prompts for login, sign in through the browser and download the archive manually. This avoids requiring a Kaggle API token for a one-time download.
