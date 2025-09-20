import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, Link, Camera, Loader2, X } from 'lucide-react';
import { motion } from 'framer-motion';
import PredictionResult from '../components/PredictionResult';
import BreedInfo from '../components/BreedInfo';
import FeedbackForm from '../components/FeedbackForm';
import GradCAMVisualization from '../components/GradCAMVisualization';
import { usePrediction } from '../context/PredictionContext';

const Home: React.FC = () => {
  const [imageUrl, setImageUrl] = useState('');
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const { state, predictBreed, clearPrediction } = usePrediction();

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        setSelectedImage(e.target?.result as string);
        setImageUrl('');
      };
      reader.readAsDataURL(file);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.gif', '.bmp', '.webp']
    },
    multiple: false
  });

  const handleUrlSubmit = async () => {
    if (!imageUrl.trim()) {
      return;
    }
    
    setSelectedImage(imageUrl);
    setImageUrl('');
  };

  const handlePredict = async () => {
    if (!selectedImage) {
      return;
    }

    if (selectedImage.startsWith('data:')) {
      // Convert data URL to file
      const response = await fetch(selectedImage);
      const blob = await response.blob();
      const file = new File([blob], 'image.jpg', { type: 'image/jpeg' });
      await predictBreed(file);
    } else {
      // Handle URL
      await predictBreed(selectedImage);
    }
  };

  const handleClear = () => {
    setSelectedImage(null);
    setImageUrl('');
    clearPrediction();
  };

  return (
    <div className="max-w-6xl mx-auto">
      {/* Hero Section */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="text-center mb-12"
      >
        <h1 className="text-5xl font-bold text-gradient mb-6">
          Indian Cattle Breed Classifier
        </h1>
        <p className="text-xl text-gray-600 max-w-3xl mx-auto">
          Upload an image or paste a URL to identify the breed of Indian cattle or buffalo using advanced AI technology
        </p>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Section */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="space-y-6"
        >
          {/* Image Upload */}
          <div className="card">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <Upload className="h-5 w-5 mr-2 text-primary-600" />
              Upload Image
            </h2>
            
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all duration-200 ${
                isDragActive
                  ? 'border-primary-500 bg-primary-50 scale-105'
                  : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
              }`}
            >
              <input {...getInputProps()} />
              <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
              {isDragActive ? (
                <p className="text-primary-600 font-medium">Drop the image here...</p>
              ) : (
                <div>
                  <p className="text-gray-600 mb-2 font-medium">
                    Drag & drop an image here, or click to select
                  </p>
                  <p className="text-sm text-gray-500">
                    Supports: JPG, PNG, GIF, BMP, WebP
                  </p>
                </div>
              )}
            </div>

            {selectedImage && (
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.3 }}
                className="mt-4 relative"
              >
                <img
                  src={selectedImage}
                  alt="Selected"
                  className="w-full h-64 object-cover rounded-lg shadow-md"
                />
                <button
                  onClick={handleClear}
                  className="absolute top-2 right-2 bg-red-500 text-white rounded-full p-1 hover:bg-red-600 transition-colors"
                >
                  <X className="h-4 w-4" />
                </button>
              </motion.div>
            )}
          </div>

          {/* URL Input */}
          <div className="card">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <Link className="h-5 w-5 mr-2 text-primary-600" />
              Or Paste Image URL
            </h2>
            <div className="flex gap-2">
              <input
                type="url"
                value={imageUrl}
                onChange={(e) => setImageUrl(e.target.value)}
                placeholder="https://example.com/image.jpg"
                className="input"
              />
              <button
                onClick={handleUrlSubmit}
                disabled={!imageUrl.trim()}
                className="btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Link className="h-4 w-4" />
              </button>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-4">
            <button
              onClick={handlePredict}
              disabled={!selectedImage || state.isLoading}
              className="flex-1 btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
            >
              {state.isLoading ? (
                <>
                  <Loader2 className="h-5 w-5 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <Camera className="h-5 w-5" />
                  Predict Breed
                </>
              )}
            </button>
            <button
              onClick={handleClear}
              className="btn btn-outline"
            >
              Clear
            </button>
          </div>
        </motion.div>

        {/* Results Section */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="space-y-6"
        >
          {state.currentPrediction && (
            <>
              <PredictionResult prediction={state.currentPrediction} />
              <BreedInfo breedInfo={state.currentPrediction.breed_info} />
              {state.currentPrediction.grad_cam_heatmap && (
                <GradCAMVisualization heatmap={state.currentPrediction.grad_cam_heatmap} />
              )}
              <FeedbackForm 
                imageId={state.currentPrediction.image_id}
                predictedBreed={state.currentPrediction.predicted_breed}
                onSubmitFeedback={usePrediction().submitFeedback}
              />
            </>
          )}
          
          {state.error && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="card border-red-200 bg-red-50"
            >
              <p className="text-red-600 font-medium">Error: {state.error}</p>
            </motion.div>
          )}
        </motion.div>
      </div>
    </div>
  );
};

export default Home;


