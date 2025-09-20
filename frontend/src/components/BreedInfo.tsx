import React from 'react';
import { MapPin, Droplets, Star, Info, Heart } from 'lucide-react';
import { motion } from 'framer-motion';

interface BreedInfoProps {
  breedInfo: {
    origin?: string;
    milk_yield?: string;
    traits?: string[];
    color?: string;
    type?: string;
    description?: string;
  };
}

const BreedInfo: React.FC<BreedInfoProps> = ({ breedInfo }) => {
  if (!breedInfo || Object.keys(breedInfo).length === 0) {
    return null;
  }

  const getTypeColor = (type: string) => {
    switch (type?.toLowerCase()) {
      case 'cow':
        return 'bg-orange-100 text-orange-800';
      case 'buffalo':
        return 'bg-blue-100 text-blue-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.2 }}
      className="card"
    >
      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <Info className="h-5 w-5 mr-2 text-primary-600" />
        Breed Information
      </h2>
      
      <div className="space-y-4">
        {/* Breed Type Badge */}
        {breedInfo.type && (
          <div className="flex justify-start">
            <span className={`px-3 py-1 rounded-full text-sm font-medium ${getTypeColor(breedInfo.type)}`}>
              {breedInfo.type.toUpperCase()}
            </span>
          </div>
        )}

        {/* Description */}
        {breedInfo.description && (
          <div className="bg-gray-50 p-4 rounded-lg">
            <p className="text-gray-700 text-sm leading-relaxed">
              {breedInfo.description}
            </p>
          </div>
        )}

        {/* Origin */}
        {breedInfo.origin && (
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: 0.1 }}
            className="flex items-start gap-3"
          >
            <MapPin className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
            <div>
              <p className="font-medium text-gray-700">Origin</p>
              <p className="text-gray-600">{breedInfo.origin}</p>
            </div>
          </motion.div>
        )}

        {/* Milk Yield */}
        {breedInfo.milk_yield && (
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: 0.2 }}
            className="flex items-start gap-3"
          >
            <Droplets className="h-5 w-5 text-green-600 mt-0.5 flex-shrink-0" />
            <div>
              <p className="font-medium text-gray-700">Milk Yield</p>
              <p className="text-gray-600">{breedInfo.milk_yield}</p>
            </div>
          </motion.div>
        )}

        {/* Color */}
        {breedInfo.color && (
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: 0.3 }}
            className="flex items-start gap-3"
          >
            <div className="h-5 w-5 bg-gray-400 rounded-full mt-0.5 flex-shrink-0" />
            <div>
              <p className="font-medium text-gray-700">Color</p>
              <p className="text-gray-600">{breedInfo.color}</p>
            </div>
          </motion.div>
        )}

        {/* Key Traits */}
        {breedInfo.traits && breedInfo.traits.length > 0 && (
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: 0.4 }}
            className="flex items-start gap-3"
          >
            <Star className="h-5 w-5 text-yellow-600 mt-0.5 flex-shrink-0" />
            <div className="flex-1">
              <p className="font-medium text-gray-700 mb-2">Key Traits</p>
              <div className="flex flex-wrap gap-2">
                {breedInfo.traits.map((trait, index) => (
                  <motion.span
                    key={index}
                    initial={{ opacity: 0, scale: 0.8 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ duration: 0.2, delay: 0.5 + index * 0.1 }}
                    className="px-3 py-1 bg-primary-100 text-primary-800 text-xs font-medium rounded-full"
                  >
                    {trait}
                  </motion.span>
                ))}
              </div>
            </div>
          </motion.div>
        )}

        {/* Additional Info */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.6 }}
          className="bg-primary-50 p-4 rounded-lg border border-primary-200"
        >
          <div className="flex items-center gap-2 text-primary-700">
            <Heart className="h-4 w-4" />
            <p className="text-sm font-medium">
              This breed is known for its excellent characteristics and is highly valued in Indian agriculture.
            </p>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
};

export default BreedInfo;


