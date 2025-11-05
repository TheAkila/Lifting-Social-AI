# Lifting Social AI Service (Python)

A Flask-based AI service that powers the LiftBot chatbot and performance prediction features.

## Features

- 🤖 **AI Chatbot**: Conversational assistant using OpenAI GPT-3.5-turbo
- 📊 **Performance Prediction**: ML model for athlete performance forecasting
- 🔌 **REST API**: Simple HTTP endpoints for integration
- 🌐 **CORS Enabled**: Works with frontend applications

## Setup

### 1. Install Python Dependencies

```bash
cd Lifting-Social-AI
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create or update `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key_here
PORT=5001
```

**Get OpenAI API Key:**
1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign up or login
3. Create a new API key
4. Copy and paste into `.env`

### 3. Run the Service

```bash
python ai_service.py
```

The service will start on `http://localhost:5001`

You should see:
```
🤖 Starting Lifting Social AI Service on port 5001...
🔑 OpenAI API Key configured: YES
 * Running on http://0.0.0.0:5001
```

## API Endpoints

### 1. Health Check
**GET** `/health`

```bash
curl http://localhost:5001/health
```

Response:
```json
{
  "status": "healthy",
  "service": "Lifting Social AI"
}
```

### 2. Chat
**POST** `/chat`

Request:
```json
{
  "message": "What products do you have?",
  "conversationHistory": [
    { "role": "user", "content": "Hello" },
    { "role": "assistant", "content": "Hi! How can I help?" }
  ]
}
```

Response:
```json
{
  "reply": "We have a variety of weightlifting products including...",
  "recommendations": {}
}
```

### 3. Predict Performance
**POST** `/predict-performance`

Request:
```json
{
  "features": [73, 145, 175, 5, 3, 2]
}
```

Response:
```json
{
  "prediction": [320.5]
}
```

## Integration with Main Backend

The Express backend (port 5000) acts as a proxy to the Python AI service (port 5001):

```
Frontend → Express Backend (5000) → Python AI Service (5001) → OpenAI
```

### Express Proxy Setup

In `lifting-social-backend/src/controllers/chat.ts`:
```typescript
const PYTHON_AI_SERVICE_URL = 'http://localhost:5001'
// Forwards requests to Python service
```

## Architecture

```
┌─────────────────────────────────────┐
│  Frontend (React/Next.js)           │
│  - Chat UI Component                │
└──────────────┬──────────────────────┘
               │
               │ POST /api/chat
               ▼
┌─────────────────────────────────────┐
│  Express Backend (Port 5000)        │
│  - Proxy Controller                 │
│  - Forwards to Python Service       │
└──────────────┬──────────────────────┘
               │
               │ POST /chat
               ▼
┌─────────────────────────────────────┐
│  Python Flask Service (Port 5001)   │
│  - ai_service.py                    │
│  - Handles AI logic                 │
└──────────────┬──────────────────────┘
               │
               │ API Request
               ▼
┌─────────────────────────────────────┐
│  OpenAI API                         │
│  - GPT-3.5-turbo                    │
│  - Chat Completions                 │
└─────────────────────────────────────┘
```

## Development

### Running in Development

1. **Terminal 1 - Python AI Service**:
   ```bash
   cd Lifting-Social-AI
   python ai_service.py
   ```

2. **Terminal 2 - Express Backend**:
   ```bash
   cd lifting-social-backend
   npm run dev
   ```

3. **Terminal 3 - Frontend**:
   ```bash
   cd lifting-social-frontend
   npm run dev
   ```

### Testing the Service

```bash
# Test health endpoint
curl http://localhost:5001/health

# Test chat endpoint
curl -X POST http://localhost:5001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello LiftBot!"}'
```

## Cost Estimation

**OpenAI GPT-3.5-turbo Pricing:**
- Input: $0.50 per 1M tokens
- Output: $1.50 per 1M tokens

**Typical Conversation:**
- ~500 tokens per exchange
- Cost: ~$0.001 per conversation
- 1000 chats/month: ~$1-2

## Troubleshooting

### "Import Error" when running Python service
```bash
pip install -r requirements.txt
```

### "Connection Refused" error from Express
- Make sure Python AI service is running on port 5001
- Check `PYTHON_AI_SERVICE_URL` in Express `.env`

### "Invalid API Key" error
- Verify OpenAI API key in Python `.env`
- Check key at https://platform.openai.com/api-keys
- Ensure billing is set up in OpenAI account

### Port 5001 already in use
Change port in `.env`:
```env
PORT=5002
```
Update Express backend:
```env
PYTHON_AI_SERVICE_URL=http://localhost:5002
```

## Future Enhancements

- [ ] Add vector database for context retrieval
- [ ] Implement RAG (Retrieval Augmented Generation)
- [ ] Cache responses for common questions
- [ ] Add rate limiting
- [ ] Implement logging and monitoring
- [ ] Add more ML models for predictions
- [ ] Support streaming responses
- [ ] Multi-language support

## Dependencies

- **Flask**: Web framework
- **flask-cors**: CORS support
- **openai**: OpenAI API client
- **python-dotenv**: Environment variables
- **scikit-learn**: ML models
- **numpy**: Numerical computing

## Production Deployment

For production, consider:
1. Use **Gunicorn** as WSGI server
2. Set up **Nginx** reverse proxy
3. Enable **HTTPS/SSL**
4. Add **authentication** for sensitive endpoints
5. Implement **rate limiting**
6. Use **environment-specific configs**
7. Set up **logging and monitoring**

---

Built with ❤️ for the Lifting Social community
