# Backend Data Directory

Place the master data Excel file here before starting the application:

```
backend/data/Bodigimar_Retailer_Master_Data_DE.xlsx
```

The file must contain 3 sheets:
1. **Store-Level Information** — store address and geo data
2. **Offer and Product Information** — product offers and pricing
3. **Campaign Data** — campaign metadata

The DataLoader service will automatically import this data on first startup.
If the stores table already has rows, the import is skipped.
