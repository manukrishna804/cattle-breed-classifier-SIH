import React from 'react';
import { CheckCircle, Clock } from 'lucide-react';
import { motion } from 'framer-motion';

interface PredictionResultProps {
  prediction: {
    predicted_breed: string;
    confidence: number;
    top_predictions: Array<{
      breed: string;
      confidence: number;
    }>;
    processing_time: number;
  };
}

const PredictionResult: React.FC<PredictionResultProps> = ({ prediction }) => {
  const confidencePercentage = Math.round(prediction.confidence * 100);
  const confidenceColor = confidencePercentage >= 80 ? 'green' : confidencePercentage >= 60 ? 'yellow' : 'red';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="card"
    >
      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <CheckCircle className="h-5 w-5 mr-2 text-primary-600" />
        Prediction Result
      </h2>
      
      <div className="space-y-4">
        {/* Main Prediction */}
        <div className={`p-4 rounded-lg border-2 ${
          confidenceColor === 'green' ? 'bg-green-50 border-green-200' :
          confidenceColor === 'yellow' ? 'bg-yellow-50 border-yellow-200' :
          'bg-red-50 border-red-200'
        }`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className={`p-2 rounded-full ${
                confidenceColor === 'green' ? 'bg-green-100' :
                confidenceColor === 'yellow' ? 'bg-yellow-100' :
                'bg-red-100'
              }`}>
                <CheckCircle className={`h-6 w-6 ${
                  confidenceColor === 'green' ? 'text-green-600' :
                  confidenceColor === 'yellow' ? 'text-yellow-600' :
                  'text-red-600'
                }`} />
              </div>
              <div>
                <p className={`font-semibold text-lg ${
                  confidenceColor === 'green' ? 'text-green-800' :
                  confidenceColor === 'yellow' ? 'text-yellow-800' :
                  'text-red-800'
                }`}>
                  {prediction.predicted_breed}
                </p>
                <p className={`text-sm ${
                  confidenceColor === 'green' ? 'text-green-600' :
                  confidenceColor === 'yellow' ? 'text-yellow-600' :
                  'text-red-600'
                }`}>
                  {confidencePercentage}% confidence
                </p>
              </div>
            </div>
            <div className="text-right">
              <div className={`w-16 h-16 rounded-full flex items-center justify-center ${
                confidenceColor === 'green' ? 'bg-green-100' :
                confidenceColor === 'yellow' ? 'bg-yellow-100' :
                'bg-red-100'
              }`}>
                <span className={`text-lg font-bold ${
                  confidenceColor === 'green' ? 'text-green-800' :
                  confidenceColor === 'yellow' ? 'text-yellow-800' :
                  'text-red-800'
                }`}>
                  {confidencePercentage}%
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Top Predictions */}
        <div>
          <h3 className="font-medium text-gray-700 mb-3">All Predictions:</h3>
          <div className="space-y-2">
            {prediction.top_predictions.map((pred, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: index * 0.1 }}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
              >
                <span className="text-sm font-medium text-gray-700">
                  {index + 1}. {pred.breed}
                </span>
                <div className="flex items-center gap-3">
                  <div className="w-20 h-2 bg-gray-200 rounded-full overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${pred.confidence * 100}%` }}
                      transition={{ duration: 0.8, delay: index * 0.1 }}
                      className="h-full bg-gradient-to-r from-primary-500 to-secondary-500"
                    />
                  </div>
                  <span className="text-sm text-gray-600 w-12 text-right font-medium">
                    {Math.round(pred.confidence * 100)}%
                  </span>
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Processing Time */}
        <div className="flex items-center justify-center text-sm text-gray-500 pt-2 border-t">
          <Clock className="h-4 w-4 mr-1" />
          Processed in {prediction.processing_time.toFixed(2)} seconds
        </div>
      </div>
    </motion.div>
  );
};

export default PredictionResult;
