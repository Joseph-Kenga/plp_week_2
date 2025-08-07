import React from 'react';
import { Box, Typography, Card, CardContent } from '@mui/material';

const Reports: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Reports & Analytics
      </Typography>
      <Card>
        <CardContent>
          <Typography variant="body1">
            This page will provide comprehensive reporting and analytics capabilities.
            Features include financial reports, portfolio analysis, collection reports,
            performance metrics, and custom report generation.
          </Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default Reports;