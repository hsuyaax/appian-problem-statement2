import { useState, useEffect } from 'react';
import { FileText, Calendar, MapPin, Building, AlertCircle } from 'lucide-react';

// US States for dropdown
const US_STATES = [
  { code: 'AL', name: 'Alabama' }, { code: 'AK', name: 'Alaska' },
  { code: 'AZ', name: 'Arizona' }, { code: 'AR', name: 'Arkansas' },
  { code: 'CA', name: 'California' }, { code: 'CO', name: 'Colorado' },
  { code: 'CT', name: 'Connecticut' }, { code: 'DE', name: 'Delaware' },
  { code: 'FL', name: 'Florida' }, { code: 'GA', name: 'Georgia' },
  { code: 'HI', name: 'Hawaii' }, { code: 'ID', name: 'Idaho' },
  { code: 'IL', name: 'Illinois' }, { code: 'IN', name: 'Indiana' },
  { code: 'IA', name: 'Iowa' }, { code: 'KS', name: 'Kansas' },
  { code: 'KY', name: 'Kentucky' }, { code: 'LA', name: 'Louisiana' },
  { code: 'ME', name: 'Maine' }, { code: 'MD', name: 'Maryland' },
  { code: 'MA', name: 'Massachusetts' }, { code: 'MI', name: 'Michigan' },
  { code: 'MN', name: 'Minnesota' }, { code: 'MS', name: 'Mississippi' },
  { code: 'MO', name: 'Missouri' }, { code: 'MT', name: 'Montana' },
  { code: 'NE', name: 'Nebraska' }, { code: 'NV', name: 'Nevada' },
  { code: 'NH', name: 'New Hampshire' }, { code: 'NJ', name: 'New Jersey' },
  { code: 'NM', name: 'New Mexico' }, { code: 'NY', name: 'New York' },
  { code: 'NC', name: 'North Carolina' }, { code: 'ND', name: 'North Dakota' },
  { code: 'OH', name: 'Ohio' }, { code: 'OK', name: 'Oklahoma' },
  { code: 'OR', name: 'Oregon' }, { code: 'PA', name: 'Pennsylvania' },
  { code: 'RI', name: 'Rhode Island' }, { code: 'SC', name: 'South Carolina' },
  { code: 'SD', name: 'South Dakota' }, { code: 'TN', name: 'Tennessee' },
  { code: 'TX', name: 'Texas' }, { code: 'UT', name: 'Utah' },
  { code: 'VT', name: 'Vermont' }, { code: 'VA', name: 'Virginia' },
  { code: 'WA', name: 'Washington' }, { code: 'WV', name: 'West Virginia' },
  { code: 'WI', name: 'Wisconsin' }, { code: 'WY', name: 'Wyoming' },
];

const CLAIM_TYPES = [
  { value: 'flood', label: 'Flood' },
  { value: 'fire', label: 'Fire' },
  { value: 'wind', label: 'Wind/Hurricane' },
  { value: 'hail', label: 'Hail' },
  { value: 'theft', label: 'Theft' },
  { value: 'liability', label: 'Liability' },
  { value: 'auto', label: 'Auto' },
  { value: 'health', label: 'Health' },
];

const PROPERTY_TYPES = [
  { value: 'residential', label: 'Residential' },
  { value: 'commercial', label: 'Commercial' },
  { value: 'industrial', label: 'Industrial' },
];

const WORKFLOW_STAGES = [
  { value: 'intake', label: 'Intake' },
  { value: 'investigation', label: 'Investigation' },
  { value: 'adjudication', label: 'Adjudication' },
  { value: 'payout', label: 'Payout' },
  { value: 'closed', label: 'Closed' },
];

const FLOOD_ZONES = ['A', 'AE', 'AH', 'AO', 'AR', 'V', 'VE', 'X'];

export default function CaseForm({ onContextChange, onFieldFocus }) {
  const [formData, setFormData] = useState({
    case_id: 'FL-2024-88721',
    claim_type: 'flood',
    state: 'FL',
    property_type: 'residential',
    workflow_stage: 'adjudication',
    loss_date: '2024-03-15',
    has_basement: true,
    flood_zone: 'AE',
    current_field: null,
  });

  // Debounce context changes
  useEffect(() => {
    const timer = setTimeout(() => {
      onContextChange(formData);
    }, 300);
    return () => clearTimeout(timer);
  }, [formData, onContextChange]);

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleFocus = (field) => {
    setFormData(prev => ({ ...prev, current_field: field }));
    if (onFieldFocus) onFieldFocus(field);
  };

  const isFloodClaim = formData.claim_type === 'flood';

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <FileText className="h-5 w-5 text-appian-blue" />
            <div>
              <h2 className="text-lg font-semibold text-gray-900">
                Case #{formData.case_id}
              </h2>
              <p className="text-sm text-gray-500">Insurance Claim Processing</p>
            </div>
          </div>
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${
            formData.workflow_stage === 'adjudication' 
              ? 'bg-yellow-100 text-yellow-800'
              : formData.workflow_stage === 'payout'
              ? 'bg-green-100 text-green-800'
              : 'bg-blue-100 text-blue-800'
          }`}>
            {WORKFLOW_STAGES.find(s => s.value === formData.workflow_stage)?.label}
          </span>
        </div>
      </div>

      {/* Form */}
      <div className="p-6 space-y-6">
        {/* Primary Info */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Claim Type
            </label>
            <select
              value={formData.claim_type}
              onChange={(e) => handleChange('claim_type', e.target.value)}
              onFocus={() => handleFocus('claim_type')}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-appian-blue focus:border-appian-blue"
            >
              {CLAIM_TYPES.map(type => (
                <option key={type.value} value={type.value}>{type.label}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Workflow Stage
            </label>
            <select
              value={formData.workflow_stage}
              onChange={(e) => handleChange('workflow_stage', e.target.value)}
              onFocus={() => handleFocus('workflow_stage')}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-appian-blue focus:border-appian-blue"
            >
              {WORKFLOW_STAGES.map(stage => (
                <option key={stage.value} value={stage.value}>{stage.label}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Location */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              <MapPin className="inline h-4 w-4 mr-1" />
              State
            </label>
            <select
              value={formData.state}
              onChange={(e) => handleChange('state', e.target.value)}
              onFocus={() => handleFocus('state')}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-appian-blue focus:border-appian-blue"
            >
              {US_STATES.map(state => (
                <option key={state.code} value={state.code}>{state.name}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              <Building className="inline h-4 w-4 mr-1" />
              Property Type
            </label>
            <select
              value={formData.property_type}
              onChange={(e) => handleChange('property_type', e.target.value)}
              onFocus={() => handleFocus('property_type')}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-appian-blue focus:border-appian-blue"
            >
              {PROPERTY_TYPES.map(type => (
                <option key={type.value} value={type.value}>{type.label}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Loss Date */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            <Calendar className="inline h-4 w-4 mr-1" />
            Date of Loss
          </label>
          <input
            type="date"
            value={formData.loss_date}
            onChange={(e) => handleChange('loss_date', e.target.value)}
            onFocus={() => handleFocus('loss_date')}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-appian-blue focus:border-appian-blue"
          />
        </div>

        {/* Flood-specific fields */}
        {isFloodClaim && (
          <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
            <h3 className="text-sm font-medium text-blue-900 mb-3 flex items-center gap-2">
              <AlertCircle className="h-4 w-4" />
              Flood Claim Details
            </h3>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Flood Zone
                </label>
                <select
                  value={formData.flood_zone}
                  onChange={(e) => handleChange('flood_zone', e.target.value)}
                  onFocus={() => handleFocus('flood_zone')}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-appian-blue focus:border-appian-blue bg-white"
                >
                  {FLOOD_ZONES.map(zone => (
                    <option key={zone} value={zone}>Zone {zone}</option>
                  ))}
                </select>
              </div>

              <div className="flex items-center">
                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={formData.has_basement}
                    onChange={(e) => handleChange('has_basement', e.target.checked)}
                    onFocus={() => handleFocus('has_basement')}
                    className="w-4 h-4 text-appian-blue border-gray-300 rounded focus:ring-appian-blue"
                  />
                  <span className="text-sm font-medium text-gray-700">
                    Property has basement
                  </span>
                </label>
              </div>
            </div>
          </div>
        )}

        {/* Coverage Decision (shown during adjudication) */}
        {formData.workflow_stage === 'adjudication' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Coverage Decision
            </label>
            <select
              onFocus={() => handleFocus('coverage_decision')}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-appian-blue focus:border-appian-blue"
              defaultValue=""
            >
              <option value="">Select decision...</option>
              <option value="approved">Approved - Full Coverage</option>
              <option value="partial">Approved - Partial Coverage</option>
              <option value="denied">Denied</option>
              <option value="pending">Pending Additional Information</option>
            </select>
          </div>
        )}
      </div>
    </div>
  );
}
