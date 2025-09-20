# 🛠️ Installation Guide - Indian Cattle Breed Classifier

## Quick Start (Recommended)

### Option 1: Simple Installation
```bash
# 1. Clone the repository
git clone <your-repo-url>
cd cattle-breed-classifier

# 2. Run the setup script
python setup.py

# 3. Start MongoDB (using Docker)
docker run -d -p 27017:27017 --name mongodb mongo:6.0

# 4. Run the simplified application
python app_simple.py
```

### Option 2: Full Installation
```bash
# 1. Install Python dependencies
pip install -r requirements-simple.txt

# 2. Install Node.js dependencies (if you have Node.js)
cd frontend
npm install
npm run build
cd ..

# 3. Start MongoDB
docker run -d -p 27017:27017 --name mongodb mongo:6.0

# 4. Run the full application
python run_app.py
```

## 🔧 Troubleshooting Common Issues

### Issue 1: Import Errors
**Problem**: `ModuleNotFoundError` or import errors
**Solution**: Use the simplified version
```bash
python app_simple.py
```

### Issue 2: TensorFlow Installation Issues
**Problem**: TensorFlow fails to install
**Solution**: Install TensorFlow separately
```bash
pip install tensorflow==2.15.0
# or for CPU only
pip install tensorflow-cpu==2.15.0
```

### Issue 3: MongoDB Connection Issues
**Problem**: Cannot connect to MongoDB
**Solution**: 
```bash
# Start MongoDB with Docker
docker run -d -p 27017:27017 --name mongodb mongo:6.0

# Or install MongoDB locally
# Windows: Download from https://www.mongodb.com/try/download/community
# macOS: brew install mongodb-community
# Ubuntu: sudo apt-get install mongodb
```

### Issue 4: Port Already in Use
**Problem**: Port 8000 is already in use
**Solution**: Change the port
```bash
# Edit app_simple.py and change port=8000 to port=8001
# Or kill the process using port 8000
lsof -ti:8000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :8000   # Windows
```

### Issue 5: Node.js Dependencies
**Problem**: Frontend build fails
**Solution**: Install Node.js and npm
```bash
# Install Node.js from https://nodejs.org/
# Then run:
cd frontend
npm install
npm run build
```

## 📋 System Requirements

### Minimum Requirements
- **Python**: 3.9 or higher
- **RAM**: 4GB
- **Storage**: 2GB free space
- **OS**: Windows 10, macOS 10.15, or Ubuntu 18.04+

### Recommended Requirements
- **Python**: 3.10 or higher
- **RAM**: 8GB or higher
- **Storage**: 5GB free space
- **GPU**: NVIDIA GPU with CUDA support (optional, for faster training)

## 🐳 Docker Installation (Alternative)

If you prefer Docker:

```bash
# 1. Build the Docker image
docker build -t cattle-classifier .

# 2. Run with Docker Compose
docker-compose up -d

# 3. Access the application
open http://localhost
```

## 🔍 Verification

After installation, verify everything works:

1. **Check API Health**:
   ```bash
   curl http://localhost:8000/health
   ```

2. **Test Prediction**:
   ```bash
   curl -X POST "http://localhost:8000/api/predict" \
        -H "Content-Type: multipart/form-data" \
        -F "file=@path/to/test/image.jpg"
   ```

3. **Check Breeds**:
   ```bash
   curl http://localhost:8000/api/breeds
   ```

## 📱 Frontend Setup (Optional)

If you want to run the React frontend:

```bash
# 1. Install Node.js (if not already installed)
# Download from https://nodejs.org/

# 2. Install dependencies
cd frontend
npm install

# 3. Start development server
npm run dev

# 4. Access at http://localhost:3000
```

## 🚀 Production Deployment

### Using Render.com
1. Connect your GitHub repository
2. Set environment variables:
   - `MONGODB_URL`: Your MongoDB connection string
   - `PORT`: 8000
3. Deploy automatically

### Using Heroku
1. Create a Heroku app
2. Add MongoDB addon
3. Deploy using the Procfile

### Using Docker
1. Build the image: `docker build -t cattle-classifier .`
2. Run: `docker run -p 8000:8000 cattle-classifier`

## 🆘 Getting Help

If you encounter issues:

1. **Check the logs**: Look for error messages in the console
2. **Verify dependencies**: Run `pip list` to check installed packages
3. **Test MongoDB**: Ensure MongoDB is running and accessible
4. **Check ports**: Make sure ports 8000 and 27017 are available
5. **Use simplified version**: Try `python app_simple.py` for basic functionality

## 📞 Support

- **GitHub Issues**: Report bugs and feature requests
- **Documentation**: Check README.md for detailed information
- **Community**: Join discussions for help and tips

---

**🎯 Once installed, you'll have a fully functional cattle breed classifier ready for use!**


