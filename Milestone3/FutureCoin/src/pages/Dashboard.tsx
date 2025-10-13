import React, { useEffect, useState } from 'react';
import Navbar from "@/components/Navbar";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { TrendingUp, TrendingDown, Activity, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import predictionService from "@/services/predictionService";

// Define the crypto data type
interface CryptoData {
  symbol: string;
  name: string;
  price: string;
  change: string;
  isPositive: boolean;
  volume: string;
  rawPrice?: number;
  rawChange?: number;
}

const Dashboard = () => {
  const { user, isAuthenticated } = useAuth();
  const [cryptoData, setCryptoData] = useState<CryptoData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // Prediction statistics state
  const [predictionStats, setPredictionStats] = useState({
    totalPredictions: 0,
    favoriteCrypto: { symbol: 'N/A', count: 0 }
  });

  // Fetch prediction statistics
  const fetchPredictionStats = async () => {
    if (!isAuthenticated || !user) {
      setPredictionStats({
        totalPredictions: 0,
        favoriteCrypto: { symbol: 'N/A', count: 0 }
      });
      return;
    }

    try {
      const predictions = await predictionService.getPredictions();
      
      // Calculate total predictions
      const totalPredictions = predictions.length;
      
      // Calculate favorite crypto (most predicted)
      const cryptoCounts: { [key: string]: number } = {};
      predictions.forEach(pred => {
        cryptoCounts[pred.symbol] = (cryptoCounts[pred.symbol] || 0) + 1;
      });
      
      let favoriteCrypto = { symbol: 'N/A', count: 0 };
      if (Object.keys(cryptoCounts).length > 0) {
        const topCrypto = Object.entries(cryptoCounts).reduce((a, b) => 
          a[1] > b[1] ? a : b
        );
        favoriteCrypto = { symbol: topCrypto[0], count: topCrypto[1] };
      }
      
      setPredictionStats({
        totalPredictions,
        favoriteCrypto
      });
      
    } catch (error) {
      console.error('Error fetching prediction stats:', error);
      setPredictionStats({
        totalPredictions: 0,
        favoriteCrypto: { symbol: 'N/A', count: 0 }
      });
    }
  };

  // Fetch real-time crypto prices
  const fetchCryptoPrices = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('http://localhost:5001/api/crypto-prices');
      const result = await response.json();
      
      if (result.success) {
        setCryptoData(result.data);
        
        // Log cache status for debugging
        if (result.cached) {
          console.log(`Using cached crypto data (age: ${result.cache_age}s, next refresh in: ${result.next_refresh}s)`);
        } else {
          console.log('Fresh crypto data fetched from API');
        }
      } else {
        setError(result.error || 'Failed to fetch crypto prices');
      }
    } catch (err) {
      console.error('Error fetching crypto prices:', err);
      setError('Unable to connect to price service');
      
      // Fallback data if API fails
      setCryptoData([
        { symbol: "BTC", name: "Bitcoin", price: "₹58,47,392.50", change: "+2.45%", isPositive: true, volume: "₹28.5B" },
        { symbol: "ETH", name: "Ethereum", price: "₹2,45,678.90", change: "+1.82%", isPositive: true, volume: "₹12.3B" },
        { symbol: "SOL", name: "Solana", price: "₹8,456.20", change: "-0.54%", isPositive: false, volume: "₹4.2B" },
        { symbol: "DOT", name: "Polkadot", price: "₹1,234.56", change: "+3.12%", isPositive: true, volume: "₹2.1B" },
        { symbol: "LINK", name: "Chainlink", price: "₹2,345.67", change: "+1.23%", isPositive: true, volume: "₹1.8B" },
        { symbol: "LTC", name: "Litecoin", price: "₹7,890.12", change: "-1.45%", isPositive: false, volume: "₹1.5B" }
      ]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCryptoPrices();
    fetchPredictionStats();
    
    // Update crypto prices every 2 minutes and prediction stats every 5 minutes
    const cryptoInterval = setInterval(fetchCryptoPrices, 120000);
    const statsInterval = setInterval(fetchPredictionStats, 300000);
    
    return () => {
      clearInterval(cryptoInterval);
      clearInterval(statsInterval);
    };
  }, [isAuthenticated, user]);
  
  const stats = [
    {
      label: "Total Predictions",
      value: predictionStats.totalPredictions.toString(),
      change: predictionStats.totalPredictions === 0 
        ? "No predictions yet" 
        : `${predictionStats.totalPredictions} predictions made`,
      icon: Activity
    },
    {
      label: "Favorite Crypto",
      value: predictionStats.favoriteCrypto.symbol,
      change: predictionStats.favoriteCrypto.count === 0 
        ? "No favorite yet" 
        : `${predictionStats.favoriteCrypto.count} predictions`,
      icon: TrendingUp
    }
  ];

  return (
    <div className="min-h-screen">
      <Navbar />
      
      <div className="pt-24 pb-12 px-4">
        <div className="container mx-auto">
          {/* Welcome Section */}
          <div className="mb-12">
            <h1 className="text-4xl md:text-5xl font-bold mb-4">
              Welcome back, <span className="gradient-text">{user?.name || 'Trader'}</span>
            </h1>
            <p className="text-xl text-muted-foreground">
              Monitor your predictions and track market trends
            </p>
          </div>

          {/* Stats Cards */}
          <div className="grid md:grid-cols-2 gap-6 mb-12">
            {stats.map((stat, index) => (
              <Card key={index} className="glass p-6 hover:shadow-elevated transition-all duration-300">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">{stat.label}</p>
                    <p className="text-3xl font-bold">{stat.value}</p>
                  </div>
                  <div className="p-3 bg-primary/10 rounded-xl">
                    <stat.icon className="h-6 w-6 text-primary" />
                  </div>
                </div>
                <p className="text-sm text-muted-foreground">{stat.change}</p>
              </Card>
            ))}
          </div>

          {/* Market Overview */}
          <div className="mb-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold">Market Overview</h2>
              <Button asChild variant="outline">
                <Link to="/predictions">
                  Make Prediction <ArrowRight className="ml-2 h-4 w-4" />
                </Link>
              </Button>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {loading ? (
                // Loading skeleton
                Array.from({ length: 6 }).map((_, index) => (
                  <Card key={index} className="glass p-6 animate-pulse">
                    <div className="flex items-center justify-between mb-4">
                      <div className="flex items-center gap-3">
                        <div className="w-12 h-12 bg-gray-300 rounded-full"></div>
                        <div>
                          <div className="h-4 bg-gray-300 rounded w-12 mb-2"></div>
                          <div className="h-3 bg-gray-300 rounded w-20"></div>
                        </div>
                      </div>
                      <div className="h-5 w-5 bg-gray-300 rounded"></div>
                    </div>
                    <div className="space-y-2">
                      <div className="h-8 bg-gray-300 rounded w-32"></div>
                      <div className="h-4 bg-gray-300 rounded w-24"></div>
                    </div>
                    <div className="h-10 bg-gray-300 rounded mt-4"></div>
                  </Card>
                ))
              ) : error ? (
                // Error state
                <div className="col-span-full text-center py-8">
                  <p className="text-muted-foreground mb-4">{error}</p>
                  <Button onClick={fetchCryptoPrices} variant="outline">
                    Retry
                  </Button>
                </div>
              ) : (
                // Crypto data cards
                cryptoData.map((crypto, index) => (
                  <Card
                    key={index}
                    className="glass p-6 hover:shadow-elevated transition-all duration-300 cursor-pointer group"
                  >
                    <div className="flex items-center justify-between mb-4">
                      <div className="flex items-center gap-3">
                        <div className="w-12 h-12 bg-gradient-primary rounded-full flex items-center justify-center font-bold">
                          {crypto.symbol[0]}
                        </div>
                        <div>
                          <h3 className="font-bold">{crypto.symbol}</h3>
                          <p className="text-sm text-muted-foreground">{crypto.name}</p>
                        </div>
                      </div>
                      {crypto.isPositive ? (
                        <TrendingUp className="h-5 w-5 text-success" />
                      ) : (
                        <TrendingDown className="h-5 w-5 text-danger" />
                      )}
                    </div>

                    <div className="space-y-2">
                      <div className="flex items-baseline gap-2">
                        <span className="text-2xl font-bold">{crypto.price}</span>
                        <span
                          className={`text-sm font-medium ${
                            crypto.isPositive ? "text-success" : "text-danger"
                          }`}
                        >
                          {crypto.change}
                        </span>
                      </div>
                      <p className="text-sm text-muted-foreground">
                        Volume: {crypto.volume}
                      </p>
                    </div>

                    <Button
                      className="w-full mt-4 bg-primary/10 hover:bg-primary/20 text-primary group-hover:bg-gradient-primary group-hover:text-white transition-all"
                    >
                      Predict Price
                    </Button>
                  </Card>
                ))
              )}
            </div>
          </div>

          {/* CTA Section */}
          <div className="glass p-8 rounded-3xl text-center">
            <h2 className="text-3xl font-bold mb-4">
              Ready to make your next prediction?
            </h2>
            <p className="text-muted-foreground mb-6 max-w-2xl mx-auto">
              Use our advanced LSTM neural networks to predict cryptocurrency prices
              with industry-leading accuracy
            </p>
            <Button asChild size="lg" className="bg-gradient-primary hover:opacity-90 glow">
              <Link to="/predictions">
                Start Predicting <ArrowRight className="ml-2 h-5 w-5" />
              </Link>
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
