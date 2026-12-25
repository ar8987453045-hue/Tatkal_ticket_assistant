from pathlib import Path
from src.excel_handler import generate_template_bytes

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)
out = data_dir / "sample_booking.xlsx"
out.write_bytes(generate_template_bytes())
print(f"Created: {out}")