import React, { useState, useEffect } from "react";
import Navbar from "@/components/Navbar";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { 
  History as HistoryIcon, 
  TrendingUp, 
  TrendingDown, 
  Calendar, 
  Clock, 
  Target,
  Trash2,
  Filter,
  Download,
  Loader2
} from "lucide-react";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import predictionService, { PredictionData } from "@/services/predictionService";
import { useAuth } from "@/contexts/AuthContext";

interface PredictionHistoryItem {
  id: string;
  timestamp: string;
  symbol: string;
  period: string;
  duration: number;
  currentPrice: number;
  predictedPrice: number;
  actualChange: number;
  predictedChange: number;
  confidence: string;
  accuracy?: number;
  status: 'pending' | 'completed' | 'expired';
}

export default function History() {
  const { user, isAuthenticated } = useAuth();
  const [predictionHistory, setPredictionHistory] = useState<PredictionHistoryItem[]>([]);
  const [filteredHistory, setFilteredHistory] = useState<PredictionHistoryItem[]>([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [filterSymbol, setFilterSymbol] = useState("all");
  const [filterPeriod, setFilterPeriod] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Load history from API on component mount
  useEffect(() => {
    loadPredictions();
  }, []);

  const loadPredictions = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Only load predictions if user is authenticated
      if (!isAuthenticated || !user) {
        setError('Please log in to view your prediction history.');
        setPredictionHistory([]);
        setFilteredHistory([]);
        return;
      }

      console.log('🔄 Attempting to load predictions from MySQL database...');
      
      // Load predictions from MySQL database
      const predictions = await predictionService.getPredictions();
      console.log('✅ Successfully loaded predictions from MySQL database:', predictions.length, 'predictions');
    
      // Convert API format to component format
      const formattedPredictions = predictions.map((pred: PredictionData) => ({
        id: pred.id!,
        timestamp: pred.timestamp,
        symbol: pred.symbol,
        period: pred.period,
        duration: pred.duration,
        currentPrice: pred.currentPrice,
        predictedPrice: pred.predictedPrice,
        actualChange: pred.actualChange || 0,
        predictedChange: pred.predictedChange,
        confidence: pred.confidence,
        accuracy: pred.accuracy,
        status: pred.status
      }));
        
      setPredictionHistory(formattedPredictions);
      setFilteredHistory(formattedPredictions);
      console.log('🎯 Now using MySQL database for prediction history!');
      
    } catch (error) {
      console.error('❌ Error loading predictions:', error);
      setError('Failed to load predictions. Please check your connection and try again.');
      setPredictionHistory([]);
      setFilteredHistory([]);
    } finally {
      setLoading(false);
    }
  };

  // Filter history based on search and filters
  useEffect(() => {
    let filtered = predictionHistory;

    if (searchTerm) {
      filtered = filtered.filter(item => 
        item.symbol.toLowerCase().includes(searchTerm.toLowerCase()) ||
        item.timestamp.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    if (filterSymbol !== "all") {
      filtered = filtered.filter(item => item.symbol === filterSymbol);
    }

    if (filterPeriod !== "all") {
      filtered = filtered.filter(item => item.period === filterPeriod);
    }

    setFilteredHistory(filtered);
  }, [searchTerm, filterSymbol, filterPeriod, predictionHistory]);

  const clearHistory = async () => {
    try {
      setLoading(true);
      await predictionService.clearAllPredictions();
      setPredictionHistory([]);
      setFilteredHistory([]);
    } catch (error) {
      console.error('Error clearing history:', error);
      setError('Failed to clear history. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const deletePrediction = async (id: string) => {
    try {
      await predictionService.deletePrediction(id);
      const updatedHistory = predictionHistory.filter(item => item.id !== id);
      setPredictionHistory(updatedHistory);
      setFilteredHistory(filteredHistory.filter(item => item.id !== id));
    } catch (error) {
      console.error('Error deleting prediction:', error);
      setError('Failed to delete prediction. Please try again.');
    }
  };

  const exportHistory = async () => {
    try {
      const exportData = await predictionService.exportPredictions();
      const dataStr = JSON.stringify(exportData.predictions, null, 2);
      const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
      
      const exportFileDefaultName = `prediction_history_${new Date().toISOString().split('T')[0]}.json`;
      
      const linkElement = document.createElement('a');
      linkElement.setAttribute('href', dataUri);
      linkElement.setAttribute('download', exportFileDefaultName);
      linkElement.click();
    } catch (error) {
      console.error('Error exporting history:', error);
      setError('Failed to export history. Please try again.');
    }
  };

  const getAccuracyColor = (accuracy: number) => {
    if (accuracy >= 80) return "text-green-600";
    if (accuracy >= 60) return "text-yellow-600";
    return "text-red-600";
  };

  const getAccuracyLevel = (accuracy: number) => {
    if (accuracy >= 80) return "High";
    if (accuracy >= 60) return "Medium";
    return "Low";
  };

  const uniqueSymbols = [...new Set(predictionHistory.map(item => item.symbol))];
  const uniquePeriods = [...new Set(predictionHistory.map(item => item.period))];

  return (
    <div className="min-h-screen bg-background">
      <Navbar />
      
      <main className="container mx-auto px-4 pt-24 pb-12">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="text-center mb-12">
            <div className="flex items-center justify-center gap-3 mb-4">
              <div className="relative">
                <HistoryIcon className="h-12 w-12 text-primary" />
                <div className="absolute inset-0 bg-primary/20 blur-xl" />
              </div>
              <h1 className="text-4xl font-bold gradient-text">Prediction History</h1>
            </div>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Track your prediction accuracy and analyze your forecasting performance over time
            </p>
            
            {/* Data Source Indicator */}
            <div className="flex items-center justify-center gap-4 mt-6">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-green-400"></div>
                <span className="text-sm text-muted-foreground">
                  🗄️ Connected to MySQL Database
                </span>
              </div>
              <span className="text-xs text-muted-foreground">
                (Real-time database connection)
              </span>
            </div>
            
            {error && (
              <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-3 mt-4 max-w-md mx-auto">
                <p className="text-yellow-200 text-sm">{error}</p>
              </div>
            )}
          </div>

          {/* Controls */}
          <div className="mb-8 space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <Input
                placeholder="Search predictions..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="glass"
              />
              
              <Select value={filterSymbol} onValueChange={setFilterSymbol}>
                <SelectTrigger className="glass">
                  <SelectValue placeholder="All Symbols" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Symbols</SelectItem>
                  {uniqueSymbols.map(symbol => (
                    <SelectItem key={symbol} value={symbol}>{symbol}</SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <Select value={filterPeriod} onValueChange={setFilterPeriod}>
                <SelectTrigger className="glass">
                  <SelectValue placeholder="All Periods" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Periods</SelectItem>
                  {uniquePeriods.map(period => (
                    <SelectItem key={period} value={period}>{period}</SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <div className="flex gap-2">
                <Button onClick={exportHistory} variant="outline" size="sm" className="flex-1">
                  <Download className="h-4 w-4 mr-2" />
                  Export
                </Button>
                <Button onClick={clearHistory} variant="destructive" size="sm" className="flex-1">
                  <Trash2 className="h-4 w-4 mr-2" />
                  Clear
                </Button>
              </div>
            </div>
          </div>

          {/* Error Message */}
          {error && (
            <Card className="glass p-6 border-red-200 bg-red-50/10">
              <div className="flex items-center gap-3">
                <div className="text-red-600">⚠️</div>
                <div>
                  <p className="text-red-600 font-medium">Error</p>
                  <p className="text-red-600/80 text-sm">{error}</p>
                </div>
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={() => {
                    setError(null);
                    loadPredictions();
                  }}
                  className="ml-auto"
                >
                  Retry
                </Button>
              </div>
            </Card>
          )}

          {/* Loading State */}
          {loading ? (
            <Card className="glass p-12 text-center">
              <Loader2 className="h-16 w-16 text-primary mx-auto mb-4 animate-spin" />
              <h3 className="text-xl font-semibold mb-2">Loading History</h3>
              <p className="text-muted-foreground">
                Fetching your prediction history...
              </p>
            </Card>
          ) : filteredHistory.length === 0 ? (
            <Card className="glass p-12 text-center">
              <HistoryIcon className="h-16 w-16 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-xl font-semibold mb-2">No Prediction History</h3>
              <p className="text-muted-foreground mb-6">
                Start making predictions to see your history here
              </p>
              <Button asChild>
                <a href="/predictions">Make Your First Prediction</a>
              </Button>
            </Card>
          ) : (
            <div className="space-y-4">
              {filteredHistory.map((prediction) => (
                <Card key={prediction.id} className="glass p-6 hover:bg-muted/5 transition-colors">
                  <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 items-center">
                    {/* Symbol and Time */}
                    <div className="lg:col-span-1">
                      <div className="font-bold text-lg">{prediction.symbol}</div>
                      <div className="text-sm text-muted-foreground flex items-center gap-1">
                        <Calendar className="h-3 w-3" />
                        {new Date(prediction.timestamp).toLocaleDateString()}
                      </div>
                      <div className="text-sm text-muted-foreground flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {prediction.period} • {prediction.duration}d
                      </div>
                    </div>

                    {/* Price Information */}
                    <div className="lg:col-span-2">
                      <div className="space-y-2">
                        <div className="flex justify-between">
                          <span className="text-sm text-muted-foreground">Current:</span>
                          <span className="font-medium">₹{prediction.currentPrice.toLocaleString('en-IN')}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-muted-foreground">Predicted:</span>
                          <span className="font-medium">₹{prediction.predictedPrice.toLocaleString('en-IN')}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-muted-foreground">Change:</span>
                          <span className={`font-medium flex items-center gap-1 ${
                            prediction.predictedChange >= 0 ? 'text-green-600' : 'text-red-600'
                          }`}>
                            {prediction.predictedChange >= 0 ? 
                              <TrendingUp className="h-3 w-3" /> : 
                              <TrendingDown className="h-3 w-3" />
                            }
                            {prediction.predictedChange.toFixed(2)}%
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* Accuracy */}
                    <div className="lg:col-span-1 text-center">
                      {prediction.accuracy !== undefined && prediction.accuracy !== null ? (
                        <div>
                          <div className={`text-2xl font-bold ${getAccuracyColor(prediction.accuracy)}`}>
                            {getAccuracyLevel(prediction.accuracy)}
                          </div>
                          <div className="text-sm text-muted-foreground">Accuracy</div>
                        </div>
                      ) : (
                        <div>
                          <div className={`text-2xl font-bold ${
                            prediction.confidence === 'High' ? 'text-green-600' : 
                            prediction.confidence === 'Medium' ? 'text-yellow-600' : 'text-red-600'
                          }`}>
                            {prediction.confidence}
                          </div>
                          <div className="text-sm text-muted-foreground">Confidence</div>
                        </div>
                      )}
                    </div>

                    {/* Actions */}
                    <div className="lg:col-span-1 flex justify-end">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => deletePrediction(prediction.id)}
                        className="text-red-600 hover:text-red-700 hover:bg-red-50"
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}