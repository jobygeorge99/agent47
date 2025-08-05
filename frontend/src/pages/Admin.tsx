import React from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Cog6ToothIcon, UserGroupIcon, DocumentTextIcon, ChartBarIcon } from '@heroicons/react/24/outline';

const Admin: React.FC = () => {
  const { user } = useAuth();

  const adminFeatures = [
    { name: 'User Management', icon: UserGroupIcon, description: 'Manage users and permissions' },
    { name: 'Knowledge Base', icon: DocumentTextIcon, description: 'Upload and manage documents' },
    { name: 'Analytics', icon: ChartBarIcon, description: 'View system analytics and reports' },
    { name: 'System Settings', icon: Cog6ToothIcon, description: 'Configure system settings' },
  ];

  return (
    <div className="py-6">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 md:px-8">
        <h1 className="text-2xl font-semibold text-gray-900">Admin Panel</h1>
      </div>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 md:px-8">
        <div className="py-4">
          <div className="border-4 border-dashed border-gray-200 rounded-lg h-96 flex items-center justify-center">
            <div className="text-center">
              <Cog6ToothIcon className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-sm font-medium text-gray-900">Admin Panel</h3>
              <p className="mt-1 text-sm text-gray-500">
                Welcome to the admin panel, {user?.first_name || user?.email}!
              </p>
              <div className="mt-6">
                <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
                  {adminFeatures.map((feature) => (
                    <div
                      key={feature.name}
                      className="bg-white overflow-hidden shadow rounded-lg hover:shadow-md transition-shadow cursor-pointer"
                    >
                      <div className="p-5">
                        <div className="flex items-center">
                          <div className="flex-shrink-0">
                            <feature.icon className="h-6 w-6 text-gray-400" />
                          </div>
                          <div className="ml-5 w-0 flex-1">
                            <dl>
                              <dt className="text-sm font-medium text-gray-900 truncate">
                                {feature.name}
                              </dt>
                              <dd className="text-sm text-gray-500">
                                {feature.description}
                              </dd>
                            </dl>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Admin; 