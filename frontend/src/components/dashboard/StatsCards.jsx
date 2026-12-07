import React from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown } from 'lucide-react';

const StatsCards = ({ stats, loading }) => {
  const colorMap = {
    orange: 'bg-orange-500/20 text-orange-500',
    green: 'bg-green-500/20 text-green-500',
    red: 'bg-red-500/20 text-red-500',
    yellow: 'bg-yellow-500/20 text-yellow-500',
  };

  if (loading) {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map(i => (
          <div key={i} className="card animate-pulse">
            <div className="h-20 bg-dark-100 rounded-lg"></div>
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
      {stats.map((stat, index) => (
        <motion.div
          key={index}
          className="card hover:border-orange-500 cursor-pointer"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: index * 0.1 }}
        >
          <div className="flex items-start justify-between">
            <div>
              <p className="text-light-400 text-sm font-medium">{stat.title}</p>
              <p className="text-3xl font-bold text-white mt-1">{stat.value}</p>
              <p className="text-xs text-light-400 mt-1">{stat.subtitle}</p>
            </div>
            <div className={`p-3 rounded-xl ${colorMap[stat.color]}`}>
              <stat.icon size={22} />
            </div>
          </div>
          {stat.trend && (
            <div className="flex items-center gap-1 mt-3 pt-3 border-t border-dark-100">
              {stat.trendUp ? (
                <TrendingUp size={16} className="text-green-500" />
              ) : (
                <TrendingDown size={16} className="text-red-500" />
              )}
              <span className={`text-sm font-medium ${stat.trendUp ? 'text-green-500' : 'text-red-500'}`}>
                {stat.trend}
              </span>
              <span className="text-xs text-light-400 ml-1">vs mois dernier</span>
            </div>
          )}
        </motion.div>
      ))}
    </div>
  );
};

export default StatsCards;