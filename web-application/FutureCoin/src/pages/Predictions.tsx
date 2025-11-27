import { useState, useEffect } from "react";
import Navbar from "@/components/Navbar";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { TrendingUp, Clock, Calendar, Zap, Activity, Loader2, History } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from "recharts";
import { useToast } from "@/hooks/use-toast";
import { useAuth } from "@/contexts/AuthContext";
import predictionService from "@/services/predictionService";

// Define the crypto data type
interface CryptoData {
  symbol: string;
  name: string;
  price: string;
  change: string;
  isPositive?: boolean;
  volume?: string;
  rawPrice?: number;
  rawChange?: number;
}

const Predictions = () => {
  const { toast } = useToast();
  const { user } = useAuth();
  const [selectedCrypto, setSelectedCrypto] = useState<string>('');
  const [selectedPeriod, setSelectedPeriod] = useState<string>('1d');
  const [duration, setDuration] = useState<number>(5);
  const [isGenerating, setIsGenerating] = useState(false);
  const [showResults, setShowResults] = useState(false);
  const [predictionResults, setPredictionResults] = useState<any>(null);
  const [cryptos, setCryptos] = useState<CryptoData[]>([]);
  const [loading, setLoading] = useState(true);

  // Fetch real-time crypto prices
  const fetchCryptoPrices = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:5001/api/crypto-prices');
      const result = await response.json();
      
      if (result.success) {
        setCryptos(result.data);
        
        // Log cache status for debugging
        if (result.cached) {
          console.log(`Using cached crypto data (age: ${result.cache_age}s)`);
        } else {
          console.log('Fresh crypto data fetched from API');
        }
      } else {
        // Fallback data if API fails
        setCryptos([
          { symbol: "BTC", name: "Bitcoin", price: "₹58,47,392", change: "+2.45%" },
          { symbol: "ETH", name: "Ethereum", price: "₹2,45,678", change: "+1.82%" },
          { symbol: "SOL", name: "Solana", price: "₹8,456", change: "-0.54%" },
          { symbol: "DOT", name: "Polkadot", price: "₹1,234", change: "+3.12%" },
          { symbol: "LINK", name: "Chainlink", price: "₹2,345", change: "+1.23%" },
          { symbol: "LTC", name: "Litecoin", price: "₹7,890", change: "-1.45%" }
        ]);
      }
    } catch (err) {
      console.error('Error fetching crypto prices:', err);
      // Fallback data if API fails
      setCryptos([
        { symbol: "BTC", name: "Bitcoin", price: "₹58,47,392", change: "+2.45%" },
        { symbol: "ETH", name: "Ethereum", price: "₹2,45,678", change: "+1.82%" },
        { symbol: "SOL", name: "Solana", price: "₹8,456", change: "-0.54%" },
        { symbol: "DOT", name: "Polkadot", price: "₹1,234", change: "+3.12%" },
        { symbol: "LINK", name: "Chainlink", price: "₹2,345", change: "+1.23%" },
        { symbol: "LTC", name: "Litecoin", price: "₹7,890", change: "-1.45%" }
      ]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCryptoPrices();
    // No auto-refresh on predictions page to further reduce API calls
  }, []);

  // Dynamic chart data generation using ML predictions or fallback data
  const generateChartData = () => {
    // If we have real ML prediction results, use them
    if (predictionResults && predictionResults.success) {
      const chartPoints = [];
      
      // Add historical data
      if (predictionResults.historical_data) {
        predictionResults.historical_data.forEach((point: any) => {
          chartPoints.push({
            time: point.time_label,
            price: point.price || point.close,
            predicted: null
          });
        });
      }
      
      // Add predictions
      if (predictionResults.predictions) {
        predictionResults.predictions.forEach((point: any) => {
          chartPoints.push({
            time: point.time_label,
            price: null,
            predicted: point.predicted || point.close
          });
        });
      }
      
      return chartPoints;
    }
    
    // Fallback: Sample chart data for display before generating predictions
    return [
      { time: "Day 1", price: 58000, predicted: null },
      { time: "Day 2", price: 58500, predicted: null },
      { time: "Day 3", price: 57800, predicted: null },
      { time: "Day 4", price: 58200, predicted: null },
      { time: "Day 5", price: 58700, predicted: null },
      { time: "Day 6", price: null, predicted: 59200 },
      { time: "Day 7", price: null, predicted: 59800 },
      { time: "Day 8", price: null, predicted: 60100 },
      { time: "Day 9", price: null, predicted: 60500 },
      { time: "Day 10", price: null, predicted: 61000 },
    ];
  };

  const chartData = generateChartData();

  // Function to save prediction to history
  const savePredictionToHistory = async (predictionData: any) => {
    const historyItem = {
      timestamp: new Date().toISOString(),
      symbol: selectedCrypto,
      period: selectedPeriod,
      duration: duration,
      currentPrice: predictionData.current_price,
      predictedPrice: predictionData.predictions[predictionData.predictions.length - 1]?.close || 0,
      actualChange: 0, // Will be updated when we check actual prices later
      predictedChange: predictionData.analysis?.total_period_change || 0,
      confidence: predictionData.analysis?.prediction_confidence || 'Low',
      status: 'pending' as const
    };

    try {
      // Try to save to database via API
      await predictionService.createPrediction(historyItem);
      console.log('Prediction saved to database successfully');
      
    } catch (error) {
      console.error('Backend not available, saving to localStorage:', error);
      
      // Fallback to localStorage if API fails
      const localHistoryItem = {
        id: `pred_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        ...historyItem
      };
      
      const existingHistory = JSON.parse(localStorage.getItem('predictionHistory') || '[]');
      const updatedHistory = [localHistoryItem, ...existingHistory];
      localStorage.setItem('predictionHistory', JSON.stringify(updatedHistory));
      
      console.log('Prediction saved to localStorage as fallback');
    }
  };

  const handleGeneratePrediction = async () => {
    if (!selectedCrypto) {
      toast({
        title: "Select a cryptocurrency",
        description: "Please select a cryptocurrency to predict",
        variant: "destructive"
      });
      return;
    }

    if (!duration || duration < 1) {
      toast({
        title: "Invalid duration",
        description: "Please enter a valid duration",
        variant: "destructive"
      });
      return;
    }

    setIsGenerating(true);
    
    try {
      // Call the ML prediction API
      const response = await fetch('http://localhost:5001/api/ml/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          symbol: selectedCrypto,
          period: selectedPeriod,
          duration: duration
        })
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to generate prediction');
      }

      const predictionData = await response.json();
      
      // Update chart data with real ML predictions
      setPredictionResults(predictionData);
      
      // Save prediction to history
      await savePredictionToHistory(predictionData);
      
      setIsGenerating(false);
      setShowResults(true);
      
      toast({
        title: "ML Prediction Generated!",
        description: `${selectedCrypto} prediction for ${duration} ${selectedPeriod === "1h" ? "hour" + (duration > 1 ? "s" : "") : "day" + (duration > 1 ? "s" : "")} using trained LSTM model. Saved to history!`,
      });
      
    } catch (error) {
      setIsGenerating(false);
      toast({
        title: "Prediction Failed",
        description: error instanceof Error ? error.message : "Failed to generate prediction",
        variant: "destructive"
      });
    }
  };

  return (
    <div className="min-h-screen">
      <Navbar />
      
      <div className="pt-24 pb-12 px-4">
        <div className="container mx-auto max-w-7xl">
          {/* Header */}
          <div className="mb-12">
            <h1 className="text-4xl md:text-5xl font-bold mb-4">
              {user?.name ? `${user.name}'s AI` : 'AI'} <span className="gradient-text">Predictions</span>
            </h1>
            <p className="text-xl text-muted-foreground">
              Select a cryptocurrency and time period to generate LSTM-powered predictions
            </p>
          </div>

          <div className="grid lg:grid-cols-3 gap-8">
            {/* Left Panel - Selection */}
            <div className="lg:col-span-1 space-y-6">
              {/* Cryptocurrency Selection */}
              <Card className="glass p-6">
                <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                  <TrendingUp className="h-5 w-5 text-primary" />
                  Select Cryptocurrency
                </h3>
                <div className="space-y-3">
                  {cryptos.map((crypto) => (
                    <button
                      key={crypto.symbol}
                      onClick={() => setSelectedCrypto(crypto.symbol)}
                      className={`w-full p-4 rounded-xl border-2 transition-all ${
                        selectedCrypto === crypto.symbol
                          ? "border-primary bg-primary/10"
                          : "border-border hover:border-primary/50"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <div className="text-left">
                          <div className="font-bold">{crypto.symbol}</div>
                          <div className="text-sm text-muted-foreground">{crypto.name}</div>
                        </div>
                        <div className="text-right">
                          <div className="font-bold text-sm">{crypto.price}</div>
                          <div className={`text-xs ${crypto.change.startsWith('+') ? 'text-success' : 'text-danger'}`}>
                            {crypto.change}
                          </div>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              </Card>

              {/* Time Period Selection */}
              <Card className="glass p-6">
                <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                  <Clock className="h-5 w-5 text-primary" />
                  Time Period
                </h3>
                <div className="grid grid-cols-2 gap-3">
                  <button
                    onClick={() => setSelectedPeriod("1h")}
                    className={`p-4 rounded-xl border-2 transition-all ${
                      selectedPeriod === "1h"
                        ? "border-primary bg-primary/10"
                        : "border-border hover:border-primary/50"
                    }`}
                  >
                    <Clock className="h-6 w-6 mx-auto mb-2 text-primary" />
                    <div className="font-bold">Hour</div>
                    <div className="text-xs text-muted-foreground">Short term</div>
                  </button>
                  <button
                    onClick={() => setSelectedPeriod("1d")}
                    className={`p-4 rounded-xl border-2 transition-all ${
                      selectedPeriod === "1d"
                        ? "border-primary bg-primary/10"
                        : "border-border hover:border-primary/50"
                    }`}
                  >
                    <Calendar className="h-6 w-6 mx-auto mb-2 text-accent" />
                    <div className="font-bold">Day</div>
                    <div className="text-xs text-muted-foreground">Long term</div>
                  </button>
                </div>
              </Card>

              {/* Duration Input */}
              <Card className="glass p-6">
                <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                  <Clock className="h-5 w-5 text-primary" />
                  Duration
                </h3>
                <div className="space-y-3">
                  <div className="flex items-center gap-3">
                    <Input
                      type="number"
                      min="1"
                      max={selectedPeriod === "1h" ? "24" : "30"}
                      value={duration}
                      onChange={(e) => setDuration(Math.max(1, parseInt(e.target.value) || 1))}
                      className="w-20 text-center font-bold"
                    />
                    <span className="text-muted-foreground">
                      {selectedPeriod === "1h" ? "hour(s)" : "day(s)"}
                    </span>
                  </div>
                  <div className="text-sm text-muted-foreground">
                    {selectedPeriod === "1h" 
                      ? `Predict for the next ${duration} hour${duration > 1 ? 's' : ''}`
                      : `Predict for the next ${duration} day${duration > 1 ? 's' : ''}`
                    }
                  </div>
                  <div className="text-xs text-muted-foreground opacity-75">
                    {selectedPeriod === "1h" 
                      ? "Range: 1-24 hours"
                      : "Range: 1-30 days"
                    }
                  </div>
                </div>
              </Card>

              {/* Generate Button */}
              <div className="space-y-3">
                <Button
                  onClick={handleGeneratePrediction}
                  disabled={isGenerating || !selectedCrypto}
                  className="w-full bg-gradient-primary hover:opacity-90 glow h-14 text-lg"
                >
                  {isGenerating ? (
                    <>
                      <div className="animate-spin mr-2 h-5 w-5 border-2 border-white/30 border-t-white rounded-full" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Zap className="mr-2 h-5 w-5" />
                      Generate Prediction
                    </>
                  )}
                </Button>
                
                <Button
                  variant="outline"
                  className="w-full"
                  asChild
                >
                  <a href="/history">
                    <History className="mr-2 h-4 w-4" />
                    View Prediction History
                  </a>
                </Button>
              </div>
            </div>

            {/* Right Panel - Results */}
            <div className="lg:col-span-2">
              {showResults ? (
                <div className="space-y-6">
                  {/* Current Price Card */}
                  <Card className="glass p-6">
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <p className="text-sm text-muted-foreground mb-1">Current Price</p>
                        <div className="flex items-baseline gap-3">
                          <span className="text-4xl font-bold">
                            {predictionResults && predictionResults.success ? 
                              `₹${predictionResults.current_price?.toLocaleString()}`
                              : selectedCrypto ? 
                                cryptos.find(crypto => crypto.symbol === selectedCrypto)?.price || "₹58,47,392.50"
                                : "₹58,47,392.50"
                            }
                          </span>
                          <span className={`text-xl font-medium ${
                            selectedCrypto ? 
                              (cryptos.find(crypto => crypto.symbol === selectedCrypto)?.isPositive !== false ? "text-success" : "text-danger")
                              : "text-success"
                          }`}>
                            {selectedCrypto ? 
                              cryptos.find(crypto => crypto.symbol === selectedCrypto)?.change || "+2.45%"
                              : "+2.45%"
                            }
                          </span>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="text-sm text-muted-foreground mb-1">24h Volume</p>
                        <p className="text-xl font-bold">
                          {selectedCrypto ? 
                            cryptos.find(crypto => crypto.symbol === selectedCrypto)?.volume || "₹28.5B"
                            : "₹28.5B"
                          }
                        </p>
                      </div>
                    </div>
                    <p className="text-sm text-muted-foreground">Last updated: Just now</p>
                  </Card>

                  {/* Predicted Price Card */}
                  <Card className="glass p-6">
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <p className="text-sm text-muted-foreground mb-1">
                          Predicted Price (
                          {predictionResults && predictionResults.success && predictionResults.duration ? 
                            `${predictionResults.duration}${selectedPeriod === '1h' ? 'h' : 'd'} ahead`
                            : selectedPeriod === '1h' ? 'Next Hour' : 'Next Day'
                          })
                        </p>
                        <div className="flex items-baseline gap-3">
                          <span className="text-4xl font-bold text-primary">
                            {predictionResults && predictionResults.success && predictionResults.predictions && predictionResults.predictions.length > 0 ? 
                              `₹${predictionResults.predictions[predictionResults.predictions.length - 1].close.toLocaleString()}`
                              : "₹59,89,234.12"
                            }
                          </span>
                          <span className={`text-xl font-medium ${
                            predictionResults && predictionResults.success && predictionResults.analysis?.total_period_change !== undefined ?
                              (predictionResults.analysis.total_period_change >= 0 ? "text-success" : "text-danger")
                              : "text-success"
                          }`}>
                            {predictionResults && predictionResults.success && predictionResults.analysis?.total_period_change !== undefined ?
                              `${predictionResults.analysis.total_period_change > 0 ? '+' : ''}${predictionResults.analysis.total_period_change.toFixed(2)}%`
                              : "+2.43%"
                            }
                          </span>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="text-sm text-muted-foreground mb-1">Confidence</p>
                        <div className="text-xl font-bold">
                          <span className={`${
                            predictionResults && predictionResults.success && predictionResults.analysis?.prediction_confidence ?
                              (predictionResults.analysis.prediction_confidence === 'High' ? "text-success" : 
                               predictionResults.analysis.prediction_confidence === 'Medium' ? "text-warning" : "text-danger")
                              : "text-success"
                          }`}>
                            {predictionResults && predictionResults.success && predictionResults.analysis?.prediction_confidence ?
                              predictionResults.analysis.prediction_confidence
                              : "High"
                            }
                          </span>
                        </div>
                        <p className="text-xs text-muted-foreground">
                          Confidence Level
                        </p>
                      </div>
                    </div>
                    <div className="grid grid-cols-2 gap-4 mt-4 pt-4 border-t border-border/50">
                      <div>
                        <p className="text-xs text-muted-foreground mb-1">Price Change</p>
                        <p className="text-sm font-medium">
                          {predictionResults && predictionResults.success && predictionResults.predictions && predictionResults.predictions.length > 0 && predictionResults.current_price !== undefined ?
                            `₹${Math.abs(predictionResults.predictions[predictionResults.predictions.length - 1].close - predictionResults.current_price).toLocaleString()}`
                            : "₹1,41,841.62"
                          }
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground mb-1">Model Used</p>
                        <p className="text-sm font-medium">
                          LSTM {selectedPeriod === '1h' ? 'Hourly' : 'Daily'}
                        </p>
                      </div>
                    </div>
                    <p className="text-sm text-muted-foreground mt-4">
                      {predictionResults && predictionResults.success ?
                        `Prediction generated: ${new Date().toLocaleTimeString()}`
                        : "AI prediction based on historical data patterns"
                      }
                    </p>
                  </Card>

                  {/* Chart */}
                  <Card className="glass p-6">
                    <h3 className="text-xl font-bold mb-6">Price Prediction Chart</h3>
                    <Tabs defaultValue="line" className="w-full">
                      <TabsList className="mb-4">
                        <TabsTrigger value="line">Line Chart</TabsTrigger>
                        <TabsTrigger value="area">Area Chart</TabsTrigger>
                      </TabsList>
                      
                      <TabsContent value="line" className="h-80">
                        <ResponsiveContainer width="100%" height="100%">
                          <LineChart data={chartData}>
                            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                            <XAxis dataKey="time" stroke="hsl(var(--muted-foreground))" />
                            <YAxis stroke="hsl(var(--muted-foreground))" />
                            <Tooltip 
                              contentStyle={{ 
                                backgroundColor: 'hsl(var(--card))',
                                border: '1px solid hsl(var(--border))',
                                borderRadius: '0.5rem'
                              }}
                            />
                            <Line 
                              type="monotone" 
                              dataKey="price" 
                              stroke="hsl(var(--primary))" 
                              strokeWidth={2}
                              dot={{ fill: 'hsl(var(--primary))' }}
                            />
                            <Line 
                              type="monotone" 
                              dataKey="predicted" 
                              stroke="hsl(var(--accent))" 
                              strokeWidth={2}
                              strokeDasharray="5 5"
                              dot={{ fill: 'hsl(var(--accent))' }}
                            />
                          </LineChart>
                        </ResponsiveContainer>
                      </TabsContent>

                      <TabsContent value="area" className="h-80">
                        <ResponsiveContainer width="100%" height="100%">
                          <AreaChart data={chartData}>
                            <defs>
                              <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3}/>
                                <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0}/>
                              </linearGradient>
                              <linearGradient id="colorPredicted" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="hsl(var(--accent))" stopOpacity={0.3}/>
                                <stop offset="95%" stopColor="hsl(var(--accent))" stopOpacity={0}/>
                              </linearGradient>
                            </defs>
                            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                            <XAxis dataKey="time" stroke="hsl(var(--muted-foreground))" />
                            <YAxis stroke="hsl(var(--muted-foreground))" />
                            <Tooltip 
                              contentStyle={{ 
                                backgroundColor: 'hsl(var(--card))',
                                border: '1px solid hsl(var(--border))',
                                borderRadius: '0.5rem'
                              }}
                            />
                            <Area 
                              type="monotone" 
                              dataKey="price" 
                              stroke="hsl(var(--primary))" 
                              fillOpacity={1}
                              fill="url(#colorPrice)"
                            />
                            <Area 
                              type="monotone" 
                              dataKey="predicted" 
                              stroke="hsl(var(--accent))" 
                              fillOpacity={1}
                              fill="url(#colorPredicted)"
                            />
                          </AreaChart>
                        </ResponsiveContainer>
                      </TabsContent>
                    </Tabs>
                  </Card>

                  {/* Analysis Cards */}
                  <div className="grid md:grid-cols-3 gap-6">
                    <Card className="glass p-6 text-center">
                      <p className="text-sm text-muted-foreground mb-2">Predicted Change</p>
                      <p className={`text-3xl font-bold ${
                        predictionResults?.analysis?.total_period_change >= 0 ? 'text-success' : 'text-danger'
                      }`}>
                        {predictionResults?.analysis?.total_period_change 
                          ? `${predictionResults.analysis.total_period_change > 0 ? '+' : ''}${predictionResults.analysis.total_period_change}%`
                          : '+4.25%'
                        }
                      </p>
                      <p className="text-sm text-muted-foreground mt-2">
                        {duration} {selectedPeriod === "1h" ? "hour" + (duration > 1 ? "s" : "") : "day" + (duration > 1 ? "s" : "")}
                      </p>
                    </Card>
                    <Card className="glass p-6 text-center">
                      <p className="text-sm text-muted-foreground mb-2">Trend</p>
                      <p className="text-3xl font-bold gradient-text">
                        {predictionResults?.analysis?.total_period_change >= 0 ? 'Bullish' : 'Bearish'}
                      </p>
                      <p className="text-sm text-muted-foreground mt-2">
                        {predictionResults?.analysis?.total_period_change >= 5 ? 'Strong upward' :
                         predictionResults?.analysis?.total_period_change >= 0 ? 'Moderate upward' :
                         predictionResults?.analysis?.total_period_change <= -5 ? 'Strong downward' : 'Moderate downward'
                        }
                      </p>
                    </Card>
                    <Card className="glass p-6 text-center">
                      <p className="text-sm text-muted-foreground mb-2">Confidence</p>
                      <p className={`text-3xl font-bold ${
                        predictionResults?.analysis?.prediction_confidence === 'High' ? 'text-success' :
                        predictionResults?.analysis?.prediction_confidence === 'Medium' ? 'text-warning' : 'text-danger'
                      }`}>
                        {predictionResults?.analysis?.prediction_confidence || 'High'}
                      </p>
                      <p className="text-sm text-muted-foreground mt-2">
                        Prediction Confidence
                      </p>
                    </Card>
                  </div>
                </div>
              ) : (
                <Card className="glass p-12 h-full flex items-center justify-center">
                  <div className="text-center max-w-md">
                    <div className="w-24 h-24 bg-gradient-primary rounded-full flex items-center justify-center mx-auto mb-6 glow">
                      <TrendingUp className="h-12 w-12" />
                    </div>
                    <h3 className="text-2xl font-bold mb-3">No Prediction Yet</h3>
                    <p className="text-muted-foreground">
                      Select a cryptocurrency and time period, then click "Generate Prediction" to see AI-powered forecasts
                    </p>
                  </div>
                </Card>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Predictions;
