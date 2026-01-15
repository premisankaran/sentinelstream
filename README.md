# SentinelStream  
### High-Throughput Real-Time Fraud Detection Engine for FinTech Transactions

---

## 📌 Project Overview

**SentinelStream** is a production-grade FinTech fraud detection engine designed for
neo-banks and payment platforms that process **high-volume, real-time credit card
transactions**.  
The system sits between an **external payment gateway** and the **bank’s internal
ledger**, ensuring fraud detection decisions are made within **200 milliseconds**.

The engine uses a **layered intelligence approach**:
- A configurable **Rule-Based Fraud Engine**
- A **Machine Learning anomaly detection model**
- Secure, immutable transaction logging

---

## 🏦 Business Use Case

Modern neo-banks handle **tens of thousands of transactions per second**.  
Any delay, duplicate charge, or fraudulent approval can cause financial loss and
regulatory risk.

**SentinelStream ensures:**
- Ultra-low latency fraud decisions
- No duplicate or double-charged transactions
- Real-time alerts for suspicious activity
- Scalable and fault-tolerant architecture

---

## ⚙️ Core Features

### 🔹 Transaction Processing
- High-speed `/transaction` REST API
- Pydantic-based strict request validation
- Redis-backed caching for user profiles

### 🔹 Fraud Detection Layer
- **Rule Engine**
  - Non-technical staff can define rules like:
    ```
    IF amount > 5000 AND location != home_country → FLAG
    ```
- **Machine Learning Model**
  - Pre-trained Isolation Forest
  - Outputs a real-time fraud risk score (0.0 – 1.0)

### 🔹 Reliability & Safety
- Idempotency keys to prevent duplicate transactions
- Immutable ledger stored in PostgreSQL
- Secure JWT-based authentication

### 🔹 Asynchronous Processing
- Celery + RabbitMQ for non-blocking alerts
- Webhooks for transaction status notifications

---

## 🧱 System Architecture

**Technology Stack**
- **API**: FastAPI (AsyncIO, high performance)
- **Database**: PostgreSQL (Immutable Ledger)
- **Cache**: Redis (Rate limiting & session data)
- **ML**: Scikit-learn (Isolation Forest)
- **Messaging**: Celery + RabbitMQ
- **Security**: JWT Authentication
- **Reverse Proxy**: Nginx
- **Containerization**: Docker

---


