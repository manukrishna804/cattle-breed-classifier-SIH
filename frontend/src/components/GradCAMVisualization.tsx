import React, { useState } from 'react';
import { Eye, EyeOff, Info } from 'lucide-react';
import { motion } from 'framer-motion';

interface GradCAMVisualizationProps {
  heatmap: string;
}

const GradCAMVisualization: React.FC<GradCAMVisualizationProps> = ({ heatmap }) => {
  const [showHeatmap, setShowHeatmap] = useState(true);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.3 }}
      className="card"
    >
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold flex items-center">
          <Info className="h-5 w-5 mr-2 text-primary-600" />
          AI Attention Map
        </h2>
        <button
          onClick={() => setShowHeatmap(!showHeatmap)}
          className="btn btn-outline flex items-center gap-2"
        >
          {showHeatmap ? (
            <>
              <EyeOff className="h-4 w-4" />
              Hide
            </>
          ) : (
            <>
              <Eye className="h-4 w-4" />
              Show
            </>
          )}
        </button>
      </div>

      {showHeatmap && (
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.3 }}
          className="space-y-4"
        >
          <div className="relative">
            <img
              src={heatmap}
              alt="Grad-CAM Heatmap"
              className="w-full h-64 object-cover rounded-lg shadow-md"
            />
            <div className="absolute top-2 left-2 bg-black bg-opacity-75 text-white px-2 py-1 rounded text-xs font-medium">
              AI Focus Areas
            </div>
          </div>
          
          <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
            <div className="flex items-start gap-3">
              <div className="w-4 h-4 bg-blue-500 rounded-full mt-1 flex-shrink-0"></div>
              <div>
                <p className="text-sm font-medium text-blue-800 mb-1">
                  What the AI is looking at
                </p>
                <p className="text-xs text-blue-600">
                  The red and yellow areas show where the AI model focused its attention 
                  when making the breed prediction. This helps understand the model's decision-making process.
                </p>
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </motion.div>
  );
};

export default GradCAMVisualization;


