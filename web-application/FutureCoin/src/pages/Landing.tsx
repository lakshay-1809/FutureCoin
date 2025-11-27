import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Brain, TrendingUp, Zap, Target, ArrowRight, BarChart3, Shield, Clock } from "lucide-react";
import Navbar from "@/components/Navbar";
import { useAuth } from "@/contexts/AuthContext";
import heroImage from "@/assets/hero-crypto.jpg";

const Landing = () => {
  const { isAuthenticated } = useAuth();
  
  const features = [
    {
      icon: Brain,
      title: "LSTM Neural Networks",
      description: "Advanced AI models trained on years of market data for accurate predictions",
      color: "text-primary"
    },
    {
      icon: BarChart3,
      title: "Real-time Data",
      description: "Live market data integration with instant price updates and analysis",
      color: "text-accent"
    },
    {
      icon: Zap,
      title: "6+ Cryptocurrencies",
      description: "Support for BTC, ETH, SOL, DOT, LINK, LTC and more",
      color: "text-primary-glow"
    },
    {
      icon: Target,
      title: "85%+ Accuracy",
      description: "Industry-leading prediction accuracy backed by rigorous testing",
      color: "text-success"
    }
  ];

  const stats = [
    { value: "50K+", label: "Active Users" },
    { value: "2M+", label: "Predictions Made" },
    { value: "87%", label: "Avg. Accuracy" },
    { value: "24/7", label: "Market Coverage" }
  ];

  const steps = [
    {
      icon: TrendingUp,
      title: "Select Cryptocurrency",
      description: "Choose from our supported cryptocurrencies including BTC, ETH, SOL, and more"
    },
    {
      icon: Clock,
      title: "Set Time Period",
      description: "Select hourly or daily predictions based on your trading strategy"
    },
    {
      icon: Brain,
      title: "Get AI Predictions",
      description: "Receive detailed LSTM-powered forecasts with confidence scores"
    }
  ];

  return (
    <div className="min-h-screen">
      <Navbar />
      
      {/* Hero Section */}
      <section className="relative pt-32 pb-20 px-4 overflow-hidden">
        {/* Background Image with Overlay */}
        <div className="absolute inset-0 z-0">
          <img 
            src={heroImage} 
            alt="Crypto Hero Background" 
            className="w-full h-full object-cover opacity-20"
          />
          <div className="absolute inset-0 bg-gradient-to-b from-background via-background/95 to-background" />
        </div>

        {/* Floating Orbs */}
        <div className="absolute top-20 left-10 w-72 h-72 bg-primary/20 rounded-full blur-3xl animate-pulse-glow" />
        <div className="absolute bottom-20 right-10 w-96 h-96 bg-accent/20 rounded-full blur-3xl animate-pulse-glow" style={{ animationDelay: "1s" }} />

        <div className="container mx-auto relative z-10">
          <div className="max-w-4xl mx-auto text-center">

            
            <h1 className="text-5xl md:text-7xl font-bold mb-6 leading-tight">
              Predict the Future of{" "}
              <span className="gradient-text">Cryptocurrency</span>
            </h1>
            
            <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
              Harness the power of advanced LSTM neural networks to predict cryptocurrency prices with industry-leading accuracy
            </p>

            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <Button 
                size="lg" 
                asChild 
                className="bg-gradient-primary hover:opacity-90 text-lg px-8 glow"
              >
                <Link to={isAuthenticated ? "/predictions" : "/login"}>
                  {isAuthenticated ? "Start Predicting" : "Login to Predict"} <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
              </Button>
              <Button 
                size="lg" 
                variant="outline" 
                asChild
                className="text-lg px-8 border-primary/30 hover:border-primary glow"
              >
                <Link to={isAuthenticated ? "/dashboard" : "/login"}>
                  {isAuthenticated ? "View Dashboard" : "Login to View Demo"}
                </Link>
              </Button>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8 mt-20">
              {stats.map((stat, index) => (
                <div key={index} className="text-center">
                  <div className="text-3xl md:text-4xl font-bold gradient-text mb-2">
                    {stat.value}
                  </div>
                  <div className="text-sm text-muted-foreground">{stat.label}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4">
        <div className="container mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-5xl font-bold mb-4">
              Why Choose <span className="gradient-text">FutureCoin</span>?
            </h2>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Cutting-edge technology meets intuitive design for the ultimate crypto prediction experience
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => (
              <div
                key={index}
                className="glass p-6 rounded-2xl hover:shadow-elevated transition-all duration-300 hover:-translate-y-1 group cursor-pointer text-center h-full"
              >
                <div className={`${feature.color} mb-4 p-3 bg-muted rounded-xl inline-block group-hover:scale-110 transition-transform `}>
                  <feature.icon className="h-6 w-6" />
                </div>
                <h3 className="text-xl font-bold mb-2">{feature.title}</h3>
                <p className="text-muted-foreground">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 px-4 bg-muted/30">
        <div className="container mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-5xl font-bold mb-4">
              How It <span className="gradient-text">Works</span>
            </h2>
            <p className="text-xl text-muted-foreground">
              Three simple steps to accurate crypto predictions
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {steps.map((step, index) => (
              <div key={index} className="relative">
                <div className="glass p-8 rounded-2xl text-center h-full">
                  <div className="w-16 h-16 bg-gradient-primary rounded-full flex items-center justify-center mx-auto mb-6 glow">
                    <step.icon className="h-8 w-8" />
                  </div>
                  <div className="absolute -top-4 -right-4 w-12 h-12 bg-primary rounded-full flex items-center justify-center font-bold text-xl glow">
                    {index + 1}
                  </div>
                  <h3 className="text-xl font-bold mb-3">{step.title}</h3>
                  <p className="text-muted-foreground">{step.description}</p>
                </div>
              </div>
            ))}
          </div>

          <div className="text-center mt-12">
            <Button size="lg" asChild className="bg-gradient-primary hover:opacity-90 glow">
              <Link to={isAuthenticated ? "/dashboard" : "/register"}>
                {isAuthenticated ? "Go to Dashboard" : "Get Started Now"} <ArrowRight className="ml-2 h-5 w-5" />
              </Link>
            </Button>
          </div>
        </div>
      </section>

      {/* Trust Section */}
      <section className="py-20 px-4">
        <div className="container mx-auto">
          <div className="glass p-12 rounded-3xl text-center max-w-4xl mx-auto glow">
            <Shield className="h-16 w-16 text-primary mx-auto mb-6" />
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Trusted by Crypto Traders Worldwide
            </h2>
            <p className="text-xl text-muted-foreground mb-8">
              Our LSTM models are continuously trained on the latest market data to provide you with the most accurate predictions possible
            </p>
            <div className="flex flex-wrap justify-center gap-4">
              <div className="px-6 py-3 glass rounded-full">
                <span className="text-sm font-medium">✓ Bank-Grade Security</span>
              </div>
              <div className="px-6 py-3 glass rounded-full">
                <span className="text-sm font-medium">✓ Real-Time Updates</span>
              </div>
              <div className="px-6 py-3 glass rounded-full">
                <span className="text-sm font-medium">✓ 24/7 Support</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-4 border-t border-border/50">
        <div className="container mx-auto">
          <div className="flex flex-col md:flex-row justify-between items-center gap-6">
            <div className="flex items-center gap-2">
              <TrendingUp className="h-6 w-6 text-primary" />
              <span className="font-bold gradient-text">FutureCoin</span>
            </div>
            <div className="text-sm text-muted-foreground">
              © 2025 FutureCoin. All rights reserved.
            </div>
            <div className="flex gap-6 text-sm text-muted-foreground">
              <a href="#" className="hover:text-primary transition-colors">Privacy</a>
              <a href="#" className="hover:text-primary transition-colors">Terms</a>
              <a href="#" className="hover:text-primary transition-colors">Contact</a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default Landing;
