import { X, FileText, ExternalLink, Download, Copy, CheckCircle } from 'lucide-react';
import { useState } from 'react';
import { getPdfUrl } from '../api';

export default function CitationModal({ citation, onClose }) {
  const [copied, setCopied] = useState(false);

  if (!citation) return null;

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

  const pdfUrl = getPdfUrl(document_id);

  const handleCopy = () => {
    const citationText = `${document_title}, ${section_id ? `§${section_id}` : ''} ${section_title || ''}, p.${page_number || 'N/A'}`;
    navigator.clipboard.writeText(citationText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleOpenPdf = () => {
    const url = page_number ? `${pdfUrl}#page=${page_number}` : pdfUrl;
    window.open(url, '_blank');
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black/50 transition-opacity"
        onClick={onClose}
      />

      {/* Modal */}
      <div className="flex min-h-full items-center justify-center p-4">
        <div className="relative bg-white rounded-xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-hidden">
          {/* Header */}
          <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-3">
                <FileText className="h-6 w-6 text-appian-blue mt-0.5" />
                <div>
                  <h2 className="text-lg font-semibold text-gray-900">
                    {document_title}
                  </h2>
                  <div className="flex items-center gap-2 mt-1 text-sm text-gray-500">
                    <span className="px-2 py-0.5 bg-gray-200 rounded text-xs">
                      {doc_type}
                    </span>
                    {jurisdiction && <span>• {jurisdiction}</span>}
                    <span>• v{version}</span>
                  </div>
                </div>
              </div>
              <button
                onClick={onClose}
                className="p-2 rounded-full hover:bg-gray-200 transition-colors"
              >
                <X className="h-5 w-5 text-gray-500" />
              </button>
            </div>
          </div>

          {/* Content */}
          <div className="p-6 overflow-y-auto max-h-[60vh]">
            {/* Location Info */}
            <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-100">
              <h3 className="text-sm font-semibold text-blue-900 mb-2">
                Source Location
              </h3>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="text-blue-600 font-medium">Section:</span>
                  <span className="ml-2 text-blue-800">
                    {section_id ? `§${section_id}` : 'N/A'}
                  </span>
                </div>
                <div>
                  <span className="text-blue-600 font-medium">Page:</span>
                  <span className="ml-2 text-blue-800">
                    {page_number || 'N/A'}
                  </span>
                </div>
                {section_title && (
                  <div className="col-span-2">
                    <span className="text-blue-600 font-medium">Title:</span>
                    <span className="ml-2 text-blue-800">{section_title}</span>
                  </div>
                )}
              </div>
            </div>

            {/* Cited Text */}
            <div className="mb-6">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">
                Cited Excerpt
              </h3>
              <blockquote className="p-4 bg-gray-50 rounded-lg border-l-4 border-appian-blue text-gray-700 italic">
                "{cited_text}"
              </blockquote>
            </div>

            {/* Relevance Score */}
            <div className="mb-6">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">
                Relevance Score
              </h3>
              <div className="flex items-center gap-3">
                <div className="flex-1 h-2 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-appian-blue to-blue-400 transition-all"
                    style={{ width: `${relevance_score * 100}%` }}
                  />
                </div>
                <span className="text-sm font-medium text-gray-600 w-12">
                  {Math.round(relevance_score * 100)}%
                </span>
              </div>
            </div>
          </div>

          {/* Footer Actions */}
          <div className="px-6 py-4 border-t border-gray-200 bg-gray-50 flex items-center justify-between">
            <button
              onClick={handleCopy}
              className="flex items-center gap-2 px-4 py-2 text-sm text-gray-600 hover:text-gray-800 hover:bg-gray-200 rounded-lg transition-colors"
            >
              {copied ? (
                <>
                  <CheckCircle className="h-4 w-4 text-green-500" />
                  Copied!
                </>
              ) : (
                <>
                  <Copy className="h-4 w-4" />
                  Copy Citation
                </>
              )}
            </button>

            <div className="flex items-center gap-2">
              <a
                href={pdfUrl}
                download
                className="flex items-center gap-2 px-4 py-2 text-sm text-gray-600 hover:text-gray-800 hover:bg-gray-200 rounded-lg transition-colors"
              >
                <Download className="h-4 w-4" />
                Download PDF
              </a>
              <button
                onClick={handleOpenPdf}
                className="flex items-center gap-2 px-4 py-2 text-sm text-white bg-appian-blue hover:bg-blue-700 rounded-lg transition-colors"
              >
                <ExternalLink className="h-4 w-4" />
                Open Document
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
