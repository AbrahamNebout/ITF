"""
etl/run_pipeline.py
Orchestrateur : charge silver, puis construit gold.
"""
from clean_to_silver import run as run_silver
from build_gold import run as run_gold


def main():
    print("=== Étape 1/2 : chargement silver ===")
    run_silver()
    print("=== Étape 2/2 : construction gold ===")
    run_gold()
    print("✅ Pipeline complet terminé (silver + gold)")


if __name__ == "__main__":
    main()