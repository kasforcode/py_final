# Поддержка — real-time чат поддержки

Минималистичный учебный проект по заданию 6.2: React + FastAPI + WebSocket.

## Запуск

```bash
cd backend
py -m pip install -r requirements.txt
uvicorn main:app --reload
```

В новом окне:

```bash
cd frontend
npm install
npm run dev
```

Откройте `http://localhost:5173`. Два окна с одним обращением увидят новые сообщения и смену статуса сразу.

