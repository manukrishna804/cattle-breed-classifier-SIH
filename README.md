# 🐄 Indian Cattle Breed Classifier

An AI-powered web application that identifies **29 Indian cattle and buffalo breeds** from a photo using deep learning. Built with FastAPI, TensorFlow, React and MongoDB, it features Grad-CAM explainability, feedback-driven incremental learning and a real-time analytics dashboard.

Built for the **Smart India Hackathon (SIH)** to support livestock management and indigenous breed conservation.

![License](https://img.shields.io/badge/License-MIT-blue)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-FF6F00)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![React](https://img.shields.io/badge/React-18-61DAFB)

---

## 🎥 Demo Video

[![Watch the demo on YouTube](https://img.youtube.com/vi/Lh8er5gu9k4/maxresdefault.jpg)](https://youtu.be/Lh8er5gu9k4)

▶️ **Watch the full demo:** [https://youtu.be/Lh8er5gu9k4](https://youtu.be/Lh8er5gu9k4)

---

## 🎯 Problem Statement

Correctly identifying indigenous cattle and buffalo breeds is difficult for farmers, field workers and veterinary staff. Misidentification affects breeding decisions, record keeping and conservation of native breeds. This project provides a fast, accessible, image-based breed identification tool that **improves over time** as users give feedback.

---

## ✨ Features

### 🤖 AI-Powered Classification
- **29 Indian cattle and buffalo breeds** supported
- **EfficientNet-B0** transfer learning model
- **Grad-CAM visualization** showing which regions of the image drove the prediction
- **Real-time prediction** with confidence scores
- **Top-3 predictions** with detailed breed information

### 📈 Incremental Learning
- Continuous model improvement through user feedback
- Automatic retraining with newly reviewed data
- Background processing for model updates
- Performance tracking and accuracy monitoring

### 🎨 Modern Web Interface
- React + TypeScript frontend with Tailwind CSS
- PWA support for mobile devices
- Drag-and-drop image upload
- URL-based image processing
- Real-time analytics dashboard and admin panel

### 📊 Analytics & Monitoring
- Real-time statistics and performance metrics
- Breed distribution analysis
- Accuracy trends over time
- User feedback tracking

---

## 🐮 Supported Breeds

| Type | Breeds |
|------|--------|
| **Cattle** | Gir, Sahiwal, Red Sindhi, Tharparkar, Kankrej, Ongole, Rathi, Deoni, Dangi, Hallikar, Amritmahal, Bargur, Kangayam, Kasaragod, Kenkatha, Kherigarh, Malnad Gidda, Nagori, Nimari, Pulikulam, Umblachery, Alambadi |
| **Buffalo** | Murrah, Jaffarabadi, Mehsana, Nili Ravi, Nagpuri, Banni, Surti |

---

## 🏗️ Architecture

```
User Image ─► React Frontend ─► FastAPI Backend ─► EfficientNet-B0 (TensorFlow)
                                     │                    │
                                     │                    └─► Prediction + Grad-CAM
                                     ▼
                                  MongoDB  ◄── User feedback ──► Incremental retraining
```

**Backend:** FastAPI, TensorFlow 2.x, MongoDB (Motor async driver), Pydantic
**Frontend:** React 18, TypeScript, Tailwind CSS, React Query, Framer Motion

### Database Schema

```js
// Images collection
{
  _id: ObjectId,
  image_path: String,
  predicted_breed: String,
  corrected_breed: String,
  confidence: Number,
  is_reviewed: Boolean,
  timestamp: Date,
  grad_cam_heatmap: String
}

// Metrics collection
{
  _id: ObjectId,
  metric_type: String,
  timestamp: Date,
  accuracy: Number,
  progress: Number
}
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- MongoDB
- Docker (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/manukrishna804/cattle-breed-classifier-SIH.git
   cd cattle-breed-classifier-SIH
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install frontend dependencies**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start MongoDB**
   ```bash
   docker run -d -p 27017:27017 --name mongodb mongo:6.0
   ```

6. **Run the application**
   ```bash
   # Terminal 1 - backend
   python -m uvicorn backend.main:app --reload --port 8000

   # Terminal 2 - frontend
   cd frontend
   npm run dev
   ```

7. **Open the app**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API docs (Swagger): http://localhost:8000/docs

See [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) for detailed setup help.

---

## 🐳 Docker Deployment

```bash
docker-compose up -d
```

Application: http://localhost  |  MongoDB: localhost:27017

Or build the image directly:

```bash
docker build -t cattle-classifier .
docker run -p 8000:8000 -e MONGODB_URL=mongodb://host.docker.internal:27017 cattle-classifier
```

For cloud hosting (Render, Heroku, Google Cloud Run, etc.) see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).

---

## 🎯 API Endpoints

| Group | Method & Path | Description |
|-------|---------------|-------------|
| Prediction | `POST /api/predict` | Upload an image or URL for breed prediction |
| | `GET /api/breeds` | List supported breeds |
| | `GET /api/breed/{name}` | Detailed breed information |
| Feedback | `POST /api/feedback` | Submit prediction feedback |
| | `GET /api/feedback/pending` | Get pending reviews |
| | `GET /api/feedback/stats` | Feedback statistics |
| Analytics | `GET /api/stats` | System statistics |
| | `GET /api/stats/trends` | Accuracy trends |
| | `GET /api/stats/breed-distribution` | Breed distribution |
| Admin | `POST /api/admin/retrain` | Start model retraining |
| | `GET /api/admin/retrain/status` | Retraining status |
| | `GET /api/admin/dashboard` | Admin dashboard data |

---

## 🧠 Model Training

```bash
python train.py --data_dir /path/to/training/data --epochs 50 --fine_tune_epochs 20
```

| Setting | Value |
|---------|-------|
| Base model | EfficientNet-B0 (ImageNet pretrained) |
| Input size | 224 × 224 × 3 |
| Output | 29 classes (softmax) |
| Optimizer / Loss | Adam / Categorical Crossentropy |
| Augmentation | Rotation, flip, zoom, shear |
| Fine-tuning | Unfreeze top layers with a lower learning rate |

### 📊 Performance
- **Model accuracy:** 85–95% (varies by breed)
- **Top-3 accuracy:** 95–98%
- **Inference time:** under 2 seconds per image
- **Model size:** ~50 MB (TFLite: ~15 MB)

---

## 📱 PWA Features
- Offline support with a service worker
- Installable on mobile devices
- Push notifications for retraining completion
- Background sync for feedback submission

---

## 🔧 Configuration

```env
MONGODB_URL=mongodb://localhost:27017
REDIS_URL=redis://localhost:6379
PORT=8000
PYTHONPATH=/app
```

---

## 🔮 Roadmap
- [ ] Mobile app (React Native)
- [ ] Multi-language support
- [ ] Integration with veterinary databases
- [ ] Real-time video classification

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m "Add amazing feature"`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Found a bug or have an idea? [Open an issue](https://github.com/manukrishna804/cattle-breed-classifier-SIH/issues).

---

## 📝 License

Released under the MIT License. See [LICENSE](LICENSE) for details.

## 👨‍💻 Author

**Manu Krishna C.K.**
GitHub: [@manukrishna804](https://github.com/manukrishna804)

## 🙏 Acknowledgments
TensorFlow, FastAPI and React teams, the Indian agriculture community for breed information, and the open-source community.

---

**Made with ❤️ for Indian Agriculture**
