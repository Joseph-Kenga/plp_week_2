import React, { useEffect, useState } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Avatar,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  Chip,
  Button,
} from '@mui/material';
import {
  TrendingUp,
  People,
  AccountBalance,
  CreditCard,
  Warning,
  CheckCircle,
} from '@mui/icons-material';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
} from 'recharts';

// Mock data for demonstration
const monthlyData = [
  { name: 'Jan', loans: 4000, collections: 2400, savings: 2400 },
  { name: 'Feb', loans: 3000, collections: 1398, savings: 2210 },
  { name: 'Mar', loans: 2000, collections: 9800, savings: 2290 },
  { name: 'Apr', loans: 2780, collections: 3908, savings: 2000 },
  { name: 'May', loans: 1890, collections: 4800, savings: 2181 },
  { name: 'Jun', loans: 2390, collections: 3800, savings: 2500 },
];

const portfolioData = [
  { name: 'Personal Loans', value: 400, color: '#0088FE' },
  { name: 'Business Loans', value: 300, color: '#00C49F' },
  { name: 'Microfinance', value: 300, color: '#FFBB28' },
  { name: 'Agricultural', value: 200, color: '#FF8042' },
];

const recentTransactions = [
  {
    id: 1,
    customer: 'John Doe',
    type: 'Loan Payment',
    amount: 5000,
    status: 'completed',
    time: '2 hours ago',
  },
  {
    id: 2,
    customer: 'Jane Smith',
    type: 'Savings Deposit',
    amount: 2500,
    status: 'completed',
    time: '4 hours ago',
  },
  {
    id: 3,
    customer: 'Mike Johnson',
    type: 'Loan Disbursement',
    amount: 15000,
    status: 'pending',
    time: '6 hours ago',
  },
];

const alerts = [
  {
    id: 1,
    message: '5 loans are overdue for payment',
    severity: 'high',
    time: '1 hour ago',
  },
  {
    id: 2,
    message: 'Daily closing not completed',
    severity: 'medium',
    time: '3 hours ago',
  },
  {
    id: 3,
    message: 'New customer registration pending approval',
    severity: 'low',
    time: '5 hours ago',
  },
];

interface MetricCardProps {
  title: string;
  value: string;
  change: string;
  changeType: 'positive' | 'negative';
  icon: React.ReactNode;
  color: string;
}

const MetricCard: React.FC<MetricCardProps> = ({ title, value, change, changeType, icon, color }) => (
  <Card sx={{ height: '100%' }}>
    <CardContent>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Box>
          <Typography color="textSecondary" gutterBottom variant="overline">
            {title}
          </Typography>
          <Typography variant="h4" component="div">
            {value}
          </Typography>
          <Typography
            variant="body2"
            sx={{
              color: changeType === 'positive' ? 'success.main' : 'error.main',
              display: 'flex',
              alignItems: 'center',
              mt: 1,
            }}
          >
            <TrendingUp sx={{ mr: 0.5, fontSize: 16 }} />
            {change}
          </Typography>
        </Box>
        <Avatar sx={{ bgcolor: color, width: 56, height: 56 }}>
          {icon}
        </Avatar>
      </Box>
    </CardContent>
  </Card>
);

const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Simulate API call
    setTimeout(() => setLoading(false), 1000);
  }, []);

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>
      
      {/* Key Metrics */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Total Customers"
            value="2,543"
            change="+12% from last month"
            changeType="positive"
            icon={<People />}
            color="#1976d2"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Active Loans"
            value="1,234"
            change="+8% from last month"
            changeType="positive"
            icon={<CreditCard />}
            color="#388e3c"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Total Savings"
            value="₹45.2L"
            change="+15% from last month"
            changeType="positive"
            icon={<AccountBalance />}
            color="#f57c00"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Collection Rate"
            value="94.5%"
            change="-2% from last month"
            changeType="negative"
            icon={<TrendingUp />}
            color="#7b1fa2"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        {/* Monthly Trends Chart */}
        <Grid item xs={12} lg={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Monthly Trends
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={monthlyData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Line type="monotone" dataKey="loans" stroke="#1976d2" strokeWidth={2} />
                  <Line type="monotone" dataKey="collections" stroke="#388e3c" strokeWidth={2} />
                  <Line type="monotone" dataKey="savings" stroke="#f57c00" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Portfolio Distribution */}
        <Grid item xs={12} lg={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Loan Portfolio Distribution
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={portfolioData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {portfolioData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Transactions */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">
                  Recent Transactions
                </Typography>
                <Button size="small">View All</Button>
              </Box>
              <List>
                {recentTransactions.map((transaction) => (
                  <ListItem key={transaction.id} divider>
                    <ListItemAvatar>
                      <Avatar>
                        {transaction.customer.charAt(0)}
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary={transaction.customer}
                      secondary={
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <Typography variant="body2">
                            {transaction.type} • ₹{transaction.amount.toLocaleString()}
                          </Typography>
                          <Chip
                            size="small"
                            label={transaction.status}
                            color={transaction.status === 'completed' ? 'success' : 'warning'}
                          />
                        </Box>
                      }
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Alerts */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">
                  System Alerts
                </Typography>
                <Button size="small">View All</Button>
              </Box>
              <List>
                {alerts.map((alert) => (
                  <ListItem key={alert.id} divider>
                    <ListItemAvatar>
                      <Avatar
                        sx={{
                          bgcolor: alert.severity === 'high' ? 'error.main' : 
                                  alert.severity === 'medium' ? 'warning.main' : 'info.main'
                        }}
                      >
                        {alert.severity === 'high' ? <Warning /> : <CheckCircle />}
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary={alert.message}
                      secondary={alert.time}
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;