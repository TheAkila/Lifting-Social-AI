#!/bin/bash

# Test the Python AI service directly
echo "🧪 Testing Python AI Service..."
echo ""
echo "1. Health Check:"
curl -s http://localhost:5001/health | python3 -m json.tool
echo ""
echo ""
echo "2. Chat Test:"
curl -s -X POST http://localhost:5001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hi! Can you tell me about Olympic weightlifting?"}' | python3 -m json.tool
echo ""
echo ""
echo "3. Test through Express Backend (make sure backend is running on port 5000):"
curl -s -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What products do you recommend for beginners?"}' | python3 -m json.tool
