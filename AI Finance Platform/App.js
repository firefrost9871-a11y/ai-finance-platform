import React, { useEffect, useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { AppBar, Toolbar, Typography, Container, Grid, Card, CardContent, LinearProgress } from '@mui/material';
import Dashboard from './components/Dashboard';
import Predictions from './components/Predictions';
import Portfolio from './components/Portfolio';
import io from 'socket.io-client';

const theme = createTheme({
  palette: {
    primary: { main: '#1e3a8a' },
    secondary: { main: '#10b981' }
  }
});

function App() {
  const [predictions, setPredictions] = useState([]);
  const [socket, setSocket] = useState(null);

  useEffect(() => {
    // WebSocket connection
    const newSocket = io('http://localhost:8000');
    setSocket(newSocket);

    newSocket.on('message', (data) => {
      console.log('Real-time update:', data);
    });

    // Fetch initial predictions
    fetchPredictions();

    return () => newSocket.close();
  }, []);

  const fetchPredictions = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/predictions/top-picks?limit=10');
      const data = await response.json();
      setPredictions(data.top_picks);
    } catch (error) {
      console.error('Error fetching predictions:', error);
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <Router>
        <AppBar position="static">
          <Toolbar>
            <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
              🤖 AI Finance Platform
            </Typography>
            <Link to="/" style={{ color: 'white', marginRight: 20, textDecoration: 'none' }}>Dashboard</Link>
            <Link to="/predictions" style={{ color: 'white', marginRight: 20, textDecoration: 'none' }}>Predictions</Link>
            <Link to="/portfolio" style={{ color: 'white', textDecoration: 'none' }}>Portfolio</Link>
          </Toolbar>
        </AppBar>

        <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
          <Routes>
            <Route path="/" element={<Dashboard predictions={predictions} />} />
            <Route path="/predictions" element={<Predictions />} />
            <Route path="/portfolio" element={<Portfolio />} />
          </Routes>
        </Container>

        {/* Live Prediction Cards */}
        <Grid container spacing={2} sx={{ position: 'fixed', bottom: 20, right: 20, width: 350 }}>
          {predictions.slice(0, 3).map((pred, index) => (
            <Grid item xs={12} key={index}>
              <Card sx={{ bgcolor: pred.recommendation.includes('BUY') ? 'success.light' : 'error.light' }}>
                <CardContent>
                  <Typography variant="h6">{pred.symbol}</Typography>
                  <Typography>Confidence: {pred.confidence.toFixed(1)}%</Typography>
                  <Typography>{pred.recommendation}</Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </Router>
    </ThemeProvider>
  );
}

export default App;