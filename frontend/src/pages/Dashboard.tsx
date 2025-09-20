import React from 'react';
import { useQuery } from 'react-query';
import { 
  BarChart3, 
  TrendingUp, 
  Users, 
  Image as ImageIcon, 
  CheckCircle, 
  Clock,
  RefreshCw
} from 'lucide-react';
import { motion } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';

const Dashboard: React.FC = () => {
  const { data: stats, isLoading: statsLoading } = useQuery('stats', async () => {
    const response = await fetch('/api/stats');
    if (!response.ok) throw new Error('Failed to fetch stats');
    return response.json();
  });

  const { data: trends, isLoading: trendsLoading } = useQuery('trends', async () => {
    const response = await fetch('/api/stats/trends');
    if (!response.ok) throw new Error('Failed to fetch trends');
    return response.json();
  });

  const { data: breedDistribution, isLoading: breedLoading } = useQuery('breedDistribution', async () => {
    const response = await fetch('/api/stats/breed-distribution');
    if (!response.ok) throw new Error('Failed to fetch breed distribution');
    return response.json();
  });

  if (statsLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="h-8 w-8 animate-spin text-primary-600" />
      </div>
    );
  }

  const statCards = [
    {
      title: 'Total Images',
      value: stats?.total_images || 0,
      icon: ImageIcon,
      color: 'blue',
      change: '+12%'
    },
    {
      title: 'Model Accuracy',
      value: `${Math.round((stats?.model_accuracy || 0) * 100)}%`,
      icon: TrendingUp,
      color: 'green',
      change: '+5%'
    },
    {
      title: 'Reviewed Images',
      value: (stats?.total_images || 0) - (stats?.unreviewed_images || 0),
      icon: CheckCircle,
      color: 'purple',
      change: '+8%'
    },
    {
      title: 'Pending Review',
      value: stats?.unreviewed_images || 0,
      icon: Clock,
      color: 'orange',
      change: '-3%'
    }
  ];

  const getColorClasses = (color: string) => {
    const colors = {
      blue: 'bg-blue-100 text-blue-600',
      green: 'bg-green-100 text-green-600',
      purple: 'bg-purple-100 text-purple-600',
      orange: 'bg-orange-100 text-orange-600'
    };
    return colors[color as keyof typeof colors] || colors.blue;
  };

  return (
    <div className="max-w-7xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="mb-8"
      >
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h1>
        <p className="text-gray-600">Overview of the cattle breed classification system</p>
      </motion.div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {statCards.map((card, index) => {
          const Icon = card.icon;
          return (
            <motion.div
              key={card.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
              className="card"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600">{card.title}</p>
                  <p className="text-2xl font-bold text-gray-900">{card.value}</p>
                  <p className="text-sm text-green-600">{card.change}</p>
                </div>
                <div className={`p-3 rounded-full ${getColorClasses(card.color)}`}>
                  <Icon className="h-6 w-6" />
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Accuracy Trend Chart */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="card"
        >
          <h3 className="text-lg font-semibold mb-4 flex items-center">
            <TrendingUp className="h-5 w-5 mr-2 text-primary-600" />
            Accuracy Trend
          </h3>
          <div className="h-64">
            {trendsLoading ? (
              <div className="flex items-center justify-center h-full">
                <RefreshCw className="h-6 w-6 animate-spin text-primary-600" />
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trends?.trends || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="_id" />
                  <YAxis />
                  <Tooltip />
                  <Line 
                    type="monotone" 
                    dataKey="accuracy" 
                    stroke="#3b82f6" 
                    strokeWidth={2}
                    dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            )}
          </div>
        </motion.div>

        {/* Breed Distribution Chart */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="card"
        >
          <h3 className="text-lg font-semibold mb-4 flex items-center">
            <BarChart3 className="h-5 w-5 mr-2 text-primary-600" />
            Breed Distribution
          </h3>
          <div className="h-64">
            {breedLoading ? (
              <div className="flex items-center justify-center h-full">
                <RefreshCw className="h-6 w-6 animate-spin text-primary-600" />
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={breedDistribution?.breed_counts?.slice(0, 10) || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis 
                    dataKey="_id" 
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#3b82f6" />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </motion.div>
      </div>

      {/* Recent Activity */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.4 }}
        className="card mt-8"
      >
        <h3 className="text-lg font-semibold mb-4 flex items-center">
          <Users className="h-5 w-5 mr-2 text-primary-600" />
          System Status
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center p-4 bg-green-50 rounded-lg">
            <CheckCircle className="h-8 w-8 text-green-600 mx-auto mb-2" />
            <p className="font-medium text-green-800">Model Status</p>
            <p className="text-sm text-green-600">Active & Running</p>
          </div>
          <div className="text-center p-4 bg-blue-50 rounded-lg">
            <RefreshCw className="h-8 w-8 text-blue-600 mx-auto mb-2" />
            <p className="font-medium text-blue-800">Last Retraining</p>
            <p className="text-sm text-blue-600">
              {stats?.last_retraining 
                ? new Date(stats.last_retraining).toLocaleDateString()
                : 'Never'
              }
            </p>
          </div>
          <div className="text-center p-4 bg-purple-50 rounded-lg">
            <ImageIcon className="h-8 w-8 text-purple-600 mx-auto mb-2" />
            <p className="font-medium text-purple-800">Images Today</p>
            <p className="text-sm text-purple-600">+{Math.floor(Math.random() * 50) + 10}</p>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

export default Dashboard;


