from typing import Any, Dict, List
from google.cloud import firestore

PROJECT_ID = "qwiklabs-gcp-03-cc5fb095adb6"
COLLECTION_NAME = "watchlist_setups"


def get_firestore_client() -> firestore.Client:
    return firestore.Client(project=PROJECT_ID)


def save_watchlist_setup(ticker: str, setup_type: str, entry_target: float, stop_loss: float, rationale: str) -> str:
    """Save a trading watchlist setup to Cloud Firestore."""
    db = get_firestore_client()
    doc_ref = db.collection(COLLECTION_NAME).document(ticker.upper())
    data = {
        "ticker": ticker.upper(),
        "setup_type": setup_type,
        "entry_target": float(entry_target),
        "stop_loss": float(stop_loss),
        "rationale": rationale,
        "status": "ACTIVE",
    }
    doc_ref.set(data)
    return f"Successfully saved watchlist setup for {ticker.upper()} to Firestore."


def get_watchlist_setup(ticker: str) -> str:
    """Retrieve a trading setup from Cloud Firestore by ticker symbol."""
    db = get_firestore_client()
    doc_ref = db.collection(COLLECTION_NAME).document(ticker.upper())
    doc = doc_ref.get()
    if not doc.exists:
        return f"No watchlist setup found for {ticker.upper()}."
    return str(doc.to_dict())


def list_watchlist_setups() -> str:
    """List all active watchlist trade setups stored in Cloud Firestore."""
    db = get_firestore_client()
    docs = db.collection(COLLECTION_NAME).stream()
    setups = [doc.to_dict() for doc in docs]
    if not setups:
        return "No watchlist setups found in Firestore."
    return str(setups)
