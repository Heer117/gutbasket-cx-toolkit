"""Minimal FastAPI entry point for Milestone 1 (Project Initialisation)."""

from fastapi import FastAPI

app = FastAPI(title="Gutbasket CX Toolkit")


@app.get("/")
def root():
    return {
        "project": "Gutbasket CX Toolkit",
        "status": "initialized",
        "modules": ["brew_buddy", "order_desk"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}
