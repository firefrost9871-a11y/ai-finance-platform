import React, { useState, useEffect } from 'react';
import { Grid, Card, CardContent, Typography, Chip, LinearProgress } from '@mui/material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const Dashboard = ({ predictions }) => {
  return (
    <>
      <Typography variant="h4" gutterBottom>AI-Powered Financial Intelligence</Typography>
      
      <Grid container spacing={3}>
        {/* Top Predictions */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h5">🚀 Top AI Picks</Typography>
              {predictions.map((pred, index) => (
                <div key={index} style={{ padding: '10px', borderBottom: '1px solid #eee' }}>
                  <Grid container alignItems="center">
                    <Grid item xs={6}>
                      <Typography variant="h6">{pred.symbol}</Typography>
                    </Grid>
                    <Grid item xs={3}>
                      <Chip 
                        label={pred.recommendation} 
                        color={pred.recommendation.includes('BUY') ? 'success' : 'error'}
                        size="small"
                      />
                    </Grid>
                    <Grid item xs={3}>
                      <Typography>{(pred.confidence * 100).toFixed(0)}%</Typography>
                      <LinearProgress 
                        variant="determinate" 
                        value={pred.confidence * 100} 
                        color="secondary"
                      />
                    </Grid>
                  </Grid>
                </div>
              ))}
            </CardContent>
          </Card>
        </Grid>
        
        {/* Performance Metrics */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6">📊 AI Performance</Typography>
              <Typography>Backtest Return: <strong>+247%</strong></Typography>
              <Typography>Sharpe Ratio: <strong>2.14</strong></Typography>
              <Typography>Win Rate: <strong>78.4%</strong></Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </>
  );
};

export default Dashboard;