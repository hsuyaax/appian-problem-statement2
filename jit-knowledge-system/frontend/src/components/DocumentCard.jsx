import { FileText, ExternalLink, BookOpen, MapPin, Clock } from 'lucide-react';
import { getPdfUrl } from '../api';

// Get score color class based on relevance
function getScoreColor(score) {
  if (score >= 0.8) return 'bg-green-500';
  if (score >= 0.6) return 'bg-yellow-500';
  return 'bg-orange-500';
}

// Get score label
function getScoreLabel(score) {
  if (score >= 0.8) return 'High';
  if (score >= 0.6) return 'Medium';
  return 'Low';
}

// Format doc type for display
function formatDocType(docType) {
  const labels = {
    policy: 'Policy',
    regulation: 'Regulation',
    sop: 'SOP',
    guideline: 'Guideline',
  };
  return labels[docType] || docType;
}

export default function DocumentCard({ citation, onViewSource }) {
  const {
    document_id,
    document_title,
    doc_type,
    jurisdiction,
    version,
    page_number,
    section_id,
    section_title,
    cited_text,
    relevance_score,
  } = citation;

  return (
    <div className="knowledge-card bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
      {/* Header */}
      <div className="px-4 py-3 bg-gray-50 border-b border-gray-200">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-2 min-w-0">
            <FileText className="h-5 w-5 text-appian-blue flex-shrink-0 mt-0.5" />
            <div className="min-w-0">
              <h3 className="text-sm font-semibold text-gray-900 truncate">
                {document_title}
              </h3>
              <div className="flex items-center gap-2 mt-1 text-xs text-gray-500">
                <span className="px-2 py-0.5 bg-gray-200 rounded">
                  {formatDocType(doc_type)}
                </span>
                {jurisdiction && (
                  <span className="flex items-center gap-1">
                    <MapPin className="h-3 w-3" />
                    {jurisdiction}
                  </span>
                )}
                <span>v{version}</span>
              </div>
            </div>
          </div>
          
          {/* Relevance Score */}
          <div className="flex flex-col items-end flex-shrink-0">
            <div className="flex items-center gap-1">
              <div className={`w-2 h-2 rounded-full ${getScoreColor(relevance_score)}`} />
              <span className="text-xs font-medium text-gray-600">
                {getScoreLabel(relevance_score)}
              </span>
            </div>
            <span className="text-xs text-gray-400">
              {Math.round(relevance_score * 100)}%
            </span>
          </div>
        </div>
      </div>

      {/* Section Info */}
      {(section_id || section_title) && (
        <div className="px-4 py-2 bg-blue-50 border-b border-blue-100">
          <div className="flex items-center gap-2 text-sm text-blue-800">
            <BookOpen className="h-4 w-4" />
            <span className="font-medium">
              {section_id && `§${section_id}`}
              {section_id && section_title && ' – '}
              {section_title}
            </span>
          </div>
          {page_number && (
            <div className="text-xs text-blue-600 mt-1 ml-6">
              Page {page_number}
            </div>
          )}
        </div>
      )}

      {/* Cited Text */}
      <div className="px-4 py-3">
        <p className="text-sm text-gray-700 leading-relaxed">
          "{cited_text}"
        </p>
      </div>

      {/* Actions */}
      <div className="px-4 py-3 bg-gray-50 border-t border-gray-200">
        <button
          onClick={() => onViewSource(citation)}
          className="flex items-center gap-2 text-sm text-appian-blue hover:text-blue-700 font-medium"
        >
          <ExternalLink className="h-4 w-4" />
          View Source
        </button>
      </div>
    </div>
  );
}
