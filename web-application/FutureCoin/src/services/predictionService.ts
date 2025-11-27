const API_BASE_URL = 'http://localhost:5001/api';

// Get auth token from localStorage
const getAuthToken = () => {
  return localStorage.getItem('token');
};

// Create headers with authentication
const getAuthHeaders = () => {
  const token = getAuthToken();
  return {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` })
  };
};

// Handle API response
const handleResponse = async (response: Response) => {
  const data = await response.json();
  
  if (!response.ok) {
    throw new Error(data.message || `HTTP error! status: ${response.status}`);
  }
  
  return data;
};

export interface PredictionData {
  id?: string;
  user_id?: number;
  timestamp: string;
  symbol: string;
  period: string;
  duration: number;
  currentPrice: number;
  predictedPrice: number;
  actualChange?: number;
  predictedChange: number;
  confidence: string;
  accuracy?: number;
  status: 'pending' | 'completed' | 'expired';
  created_at?: string;
}

export const predictionService = {
  // Get all predictions for the current user
  async getPredictions(limit?: number, offset?: number): Promise<PredictionData[]> {
    const params = new URLSearchParams();
    if (limit) params.append('limit', limit.toString());
    if (offset) params.append('offset', offset.toString());
    
    const url = `${API_BASE_URL}/predictions${params.toString() ? '?' + params.toString() : ''}`;
    
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    const data = await handleResponse(response);
    return data.predictions;
  },

  // Create a new prediction
  async createPrediction(predictionData: Omit<PredictionData, 'id' | 'user_id' | 'created_at'>): Promise<PredictionData> {
    const response = await fetch(`${API_BASE_URL}/predictions`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(predictionData)
    });
    
    const data = await handleResponse(response);
    return data.prediction;
  },

  // Get a specific prediction
  async getPrediction(predictionId: string): Promise<PredictionData> {
    const response = await fetch(`${API_BASE_URL}/predictions/${predictionId}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    const data = await handleResponse(response);
    return data.prediction;
  },

  // Update a prediction (usually with actual results)
  async updatePrediction(predictionId: string, updates: Partial<PredictionData>): Promise<PredictionData> {
    const response = await fetch(`${API_BASE_URL}/predictions/${predictionId}`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify(updates)
    });
    
    const data = await handleResponse(response);
    return data.prediction;
  },

  // Delete a specific prediction
  async deletePrediction(predictionId: string): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/predictions/${predictionId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    
    await handleResponse(response);
  },

  // Clear all predictions for the current user
  async clearAllPredictions(): Promise<{ deleted_count: number }> {
    const response = await fetch(`${API_BASE_URL}/predictions/clear`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    
    const data = await handleResponse(response);
    return { deleted_count: data.deleted_count };
  },

  // Get prediction statistics
  async getPredictionStats(): Promise<any> {
    const response = await fetch(`${API_BASE_URL}/predictions/stats`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    const data = await handleResponse(response);
    return data.stats;
  },

  // Export predictions as JSON
  async exportPredictions(): Promise<{ predictions: PredictionData[], exported_at: string }> {
    const response = await fetch(`${API_BASE_URL}/predictions/export`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    const data = await handleResponse(response);
    return {
      predictions: data.predictions,
      exported_at: data.exported_at
    };
  },

  // Migrate localStorage data to backend (one-time migration helper)
  async migrateLocalStorageData(): Promise<void> {
    const localData = localStorage.getItem('predictionHistory');
    if (!localData) return;

    try {
      const predictions = JSON.parse(localData);
      
      for (const prediction of predictions) {
        // Convert localStorage format to API format
        const apiPrediction = {
          timestamp: prediction.timestamp,
          symbol: prediction.symbol,
          period: prediction.period,
          duration: prediction.duration,
          currentPrice: prediction.currentPrice,
          predictedPrice: prediction.predictedPrice,
          actualChange: prediction.actualChange,
          predictedChange: prediction.predictedChange,
          confidence: prediction.confidence,
          accuracy: prediction.accuracy,
          status: prediction.status
        };
        
        await this.createPrediction(apiPrediction);
      }
      
      // Remove localStorage data after successful migration
      localStorage.removeItem('predictionHistory');
      console.log('Successfully migrated localStorage predictions to database');
      
    } catch (error) {
      console.error('Error migrating localStorage data:', error);
      throw error;
    }
  }
};

export default predictionService;