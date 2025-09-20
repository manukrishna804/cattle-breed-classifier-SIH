import { createContext, useContext, useReducer, ReactNode } from 'react';
import toast from 'react-hot-toast';

interface Prediction {
  predicted_breed: string;
  confidence: number;
  top_predictions: Array<{
    breed: string;
    confidence: number;
    breed_info: any;
  }>;
  breed_info: any;
  processing_time: number;
  image_id: string;
  grad_cam_heatmap?: string;
}

interface PredictionState {
  currentPrediction: Prediction | null;
  isLoading: boolean;
  error: string | null;
}

type PredictionAction =
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'SET_PREDICTION'; payload: Prediction }
  | { type: 'SET_ERROR'; payload: string }
  | { type: 'CLEAR_PREDICTION' };

const initialState: PredictionState = {
  currentPrediction: null,
  isLoading: false,
  error: null,
};

function predictionReducer(state: PredictionState, action: PredictionAction): PredictionState {
  switch (action.type) {
    case 'SET_LOADING':
      return { ...state, isLoading: action.payload, error: null };
    case 'SET_PREDICTION':
      return { 
        ...state, 
        currentPrediction: action.payload, 
        isLoading: false, 
        error: null 
      };
    case 'SET_ERROR':
      return { 
        ...state, 
        error: action.payload, 
        isLoading: false 
      };
    case 'CLEAR_PREDICTION':
      return { 
        ...state, 
        currentPrediction: null, 
        error: null 
      };
    default:
      return state;
  }
}

interface PredictionContextType {
  state: PredictionState;
  predictBreed: (file: File | string) => Promise<void>;
  submitFeedback: (imageId: string, isCorrect: boolean, correctedBreed?: string) => Promise<void>;
  clearPrediction: () => void;
}

const PredictionContext = createContext<PredictionContextType | undefined>(undefined);

export function PredictionProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(predictionReducer, initialState);

  const predictBreed = async (file: File | string) => {
    dispatch({ type: 'SET_LOADING', payload: true });
    
    try {
      const formData = new FormData();
      
      if (typeof file === 'string') {
        // Handle URL
        const response = await fetch('/api/predict', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ image_url: file }),
        });
        
        if (!response.ok) {
          throw new Error('Prediction failed');
        }
        
        const result = await response.json();
        dispatch({ type: 'SET_PREDICTION', payload: result });
        toast.success('Breed prediction completed!');
        
      } else {
        // Handle file upload
        formData.append('file', file);
        
        const response = await fetch('/api/predict', {
          method: 'POST',
          body: formData,
        });

        if (!response.ok) {
          throw new Error('Prediction failed');
        }

        const result = await response.json();
        dispatch({ type: 'SET_PREDICTION', payload: result });
        toast.success('Breed prediction completed!');
      }
      
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to predict breed';
      dispatch({ type: 'SET_ERROR', payload: errorMessage });
      toast.error(errorMessage);
    }
  };

  const submitFeedback = async (imageId: string, isCorrect: boolean, correctedBreed?: string) => {
    try {
      const response = await fetch('/api/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          image_id: imageId,
          is_correct: isCorrect,
          corrected_breed: correctedBreed,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to submit feedback');
      }

      toast.success('Feedback submitted successfully!');
      
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to submit feedback';
      toast.error(errorMessage);
    }
  };

  const clearPrediction = () => {
    dispatch({ type: 'CLEAR_PREDICTION' });
  };

  return (
    <PredictionContext.Provider value={{ state, predictBreed, submitFeedback, clearPrediction }}>
      {children}
    </PredictionContext.Provider>
  );
}

export function usePrediction() {
  const context = useContext(PredictionContext);
  if (context === undefined) {
    throw new Error('usePrediction must be used within a PredictionProvider');
  }
  return context;
}
