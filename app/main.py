import sys
from app.services.ingestion import IngestionService
from app.services.query import QueryService

def main():
    if len(sys.argv) < 2:
        print("Usage: python -m app.main [ingest|query]")
        return

    mode = sys.argv[1].lower()
    if mode == "ingest":
        IngestionService().run()
    elif mode == "query":
        service = QueryService()
        print("RAG System Ready. Type 'exit' to quit.")
        while True:
            q = input("\nUser: ")
            if q.lower() in ['exit', 'quit']: break
            print(f"\nAI: {service.ask(q)}")
    else:
        print("Invalid mode. Use 'ingest' or 'query'.")

if __name__ == "__main__":
    main()
