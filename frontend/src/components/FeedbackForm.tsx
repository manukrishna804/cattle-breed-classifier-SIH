import React, { useState } from 'react';
import { CheckCircle, XCircle } from 'lucide-react';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';

interface FeedbackFormProps {
  imageId: string;
  predictedBreed: string;
  onSubmitFeedback: (imageId: string, isCorrect: boolean, correctedBreed?: string) => Promise<void>;
}

const FeedbackForm: React.FC<FeedbackFormProps> = ({ 
  imageId, 
  predictedBreed, 
  onSubmitFeedback 
}) => {
  const [isCorrect, setIsCorrect] = useState<boolean | null>(null);
  const [correctedBreed, setCorrectedBreed] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showBreedSelector, setShowBreedSelector] = useState(false);

  const handleFeedback = async (correct: boolean) => {
    setIsCorrect(correct);
    if (!correct) {
      setShowBreedSelector(true);
    } else {
      setIsSubmitting(true);
      try {
        await onSubmitFeedback(imageId, true);
        toast.success('Thank you for your feedback!');
      } catch (error) {
        toast.error('Failed to submit feedback');
      } finally {
        setIsSubmitting(false);
      }
    }
  };

  const handleSubmitCorrection = async () => {
    if (!correctedBreed.trim()) {
      toast.error('Please select the correct breed');
      return;
    }

    setIsSubmitting(true);
    try {
      await onSubmitFeedback(imageId, false, correctedBreed);
      toast.success('Thank you for the correction!');
      setShowBreedSelector(false);
    } catch (error) {
      toast.error('Failed to submit correction');
    } finally {
      setIsSubmitting(false);
    }
  };

  // Mock breed list - in real app, this would come from API
  const availableBreeds = [
    'Gir Cow', 'Sahiwal Cow', 'Red Sindhi Cow', 'Tharparkar Cow',
    'Kankrej Cow', 'Ongole Cow', 'Rathi Cow', 'Deoni Cow',
    'Dangi Cow', 'Hallikar Cow', 'Amritmahal Cow', 'Bargur Cow',
    'Kangayam Cow', 'Kasaragod Cow', 'Kenkatha Cow', 'Kherigarh Cow',
    'Malnad Gidda Cow', 'Nagori Cow', 'Nimari Cow', 'Pulikulam Cow',
    'Umblachery Cow', 'Alambadi Cow', 'Murrah Buffalo', 'Jaffarabadi Buffalo',
    'Mehsana Buffalo', 'Nili Ravi Buffalo', 'Nagpuri Buffalo', 'Banni Buffalo',
    'Shurti Buffalo'
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.4 }}
      className="card"
    >
      <h2 className="text-xl font-semibold mb-4">Was this prediction correct?</h2>
      
      <div className="space-y-4">
        {/* Feedback Buttons */}
        <div className="flex gap-4">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => handleFeedback(true)}
            disabled={isSubmitting}
            className={`flex-1 btn flex items-center justify-center gap-2 ${
              isCorrect === true 
                ? 'btn-secondary' 
                : 'btn-outline hover:bg-green-50 hover:border-green-300'
            }`}
          >
            <CheckCircle className="h-5 w-5" />
            Correct
          </motion.button>
          
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => handleFeedback(false)}
            disabled={isSubmitting}
            className={`flex-1 btn flex items-center justify-center gap-2 ${
              isCorrect === false 
                ? 'bg-red-600 text-white hover:bg-red-700' 
                : 'btn-outline hover:bg-red-50 hover:border-red-300'
            }`}
          >
            <XCircle className="h-5 w-5" />
            Incorrect
          </motion.button>
        </div>

        {/* Breed Correction */}
        {showBreedSelector && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            transition={{ duration: 0.3 }}
            className="space-y-4 p-4 bg-gray-50 rounded-lg border"
          >
            <div>
              <label className="label">
                What is the correct breed?
              </label>
              <select
                value={correctedBreed}
                onChange={(e) => setCorrectedBreed(e.target.value)}
                className="input"
              >
                <option value="">Select the correct breed...</option>
                {availableBreeds
                  .filter(breed => breed !== predictedBreed)
                  .map(breed => (
                    <option key={breed} value={breed}>
                      {breed}
                    </option>
                  ))}
              </select>
            </div>
            
            <div className="flex gap-2">
              <button
                onClick={handleSubmitCorrection}
                disabled={!correctedBreed || isSubmitting}
                className="btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isSubmitting ? 'Submitting...' : 'Submit Correction'}
              </button>
              
              <button
                onClick={() => {
                  setShowBreedSelector(false);
                  setCorrectedBreed('');
                  setIsCorrect(null);
                }}
                className="btn btn-outline"
              >
                Cancel
              </button>
            </div>
          </motion.div>
        )}

        {/* Success Message */}
        {isCorrect === true && !showBreedSelector && (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-green-50 p-4 rounded-lg border border-green-200"
          >
            <div className="flex items-center gap-2 text-green-700">
              <CheckCircle className="h-5 w-5" />
              <span className="font-medium">Thank you for confirming the prediction!</span>
            </div>
          </motion.div>
        )}

        {/* Help Text */}
        <div className="text-sm text-gray-500 bg-gray-50 p-3 rounded-lg">
          <p>
            Your feedback helps improve the AI model's accuracy. 
            The more corrections you provide, the better the model becomes at identifying cattle breeds.
          </p>
        </div>
      </div>
    </motion.div>
  );
};

export default FeedbackForm;
