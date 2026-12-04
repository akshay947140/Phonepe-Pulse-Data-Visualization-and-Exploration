"""Run the full pipeline: clean -> KPIs -> EDA charts.   Usage: python main.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))
import data_cleaning, kpi_calculations, data_analysis

if __name__ == "__main__":
    data_cleaning.main(); kpi_calculations.main(); data_analysis.main()
    print("\nPipeline complete.")
