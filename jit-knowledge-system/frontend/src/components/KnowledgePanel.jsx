import { useState, useEffect, useCallback } from 'react';
import { Search, RefreshCw, AlertTriangle, Clock, Sparkles } from 'lucide-react';
import { retrieveDocuments } from '../api';
import DocumentCard from './DocumentCard';

export default function KnowledgePanel({ caseContext, onViewSource }) {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastQuery, setLastQuery] = useState('');

  // Fetch relevant documents when context changes
  const fetchRelevantDocs = useCallback(async () => {
    if (!caseContext || !caseContext.case_id) return;

    setLoading(true);
    setError(null);

    try {
      const response = await retrieveDocuments(caseContext, 5);
      setResults(response);
      setLastQuery(response.query_generated);
    } catch (err) {
      console.error('Retrieval error:', err);
      setError(err.response?.data?.detail || 'Failed to retrieve documents');
    } finally {
      setLoading(false);
    }
  }, [caseContext]);

  // Debounced fetch on context change
  useEffect(() => {
    const timer = setTimeout(() => {
      fetchRelevantDocs();
    }, 500);
    return () => clearTimeout(timer);
  }, [fetchRelevantDocs]);

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 h-full flex flex-col">
      {/* Header */}
      <div className="px-4 py-3 border-b border-gray-200 bg-gradient-to-r from-appian-blue to-blue-600">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-white" />
            <h2 className="text-lg font-semibold text-white">
              Knowledge Panel
            </h2>
          </div>
          <button
            onClick={fetchRelevantDocs}
            disabled={loading}
            className="p-1.5 rounded-md hover:bg-white/20 transition-colors disabled:opacity-50"
            title="Refresh"
          >
            <RefreshCw className={`h-4 w-4 text-white ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
        <p className="text-sm text-blue-100 mt-1">
          Context-aware policy suggestions
        </p>
      </div>

      {/* Query Display */}
      {lastQuery && (
        <div className="px-4 py-2 bg-gray-50 border-b border-gray-200">
          <div className="flex items-start gap-2">
            <Search className="h-4 w-4 text-gray-400 mt-0.5 flex-shrink-0" />
            <p className="text-xs text-gray-500 leading-relaxed">
              <span className="font-medium">Query: </span>
              {lastQuery}
            </p>
          </div>
        </div>
      )}

      {/* Content Area */}
      <div className="flex-1 overflow-y-auto p-4">
        {/* Loading State */}
        {loading && (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="animate-pulse">
                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2" />
                <div className="h-3 bg-gray-200 rounded w-1/2 mb-4" />
                <div className="h-20 bg-gray-100 rounded" />
              </div>
            ))}
          </div>
        )}

        {/* Error State */}
        {error && !loading && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <AlertTriangle className="h-10 w-10 text-red-400 mb-3" />
            <p className="text-sm text-gray-600 mb-2">Failed to load suggestions</p>
            <p className="text-xs text-gray-400 mb-4">{error}</p>
            <button
              onClick={fetchRelevantDocs}
              className="text-sm text-appian-blue hover:underline"
            >
              Try again
            </button>
          </div>
        )}

        {/* Results */}
        {!loading && !error && results && (
          <>
            {/* Stats Bar */}
            <div className="flex items-center justify-between mb-4 text-xs text-gray-500">
              <span>{results.total_results} relevant document{results.total_results !== 1 ? 's' : ''}</span>
              <span className="flex items-center gap-1">
                <Clock className="h-3 w-3" />
                {results.retrieval_time_ms}ms
              </span>
            </div>

            {/* Recent Updates Warning */}
            {results.has_recent_updates && (
              <div className="mb-4 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                <div className="flex items-start gap-2">
                  <AlertTriangle className="h-4 w-4 text-yellow-600 mt-0.5" />
                  <div>
                    <p className="text-sm font-medium text-yellow-800">
                      Recent Policy Updates
                    </p>
                    <p className="text-xs text-yellow-700 mt-0.5">
                      Some policies shown below have been updated in the last 30 days.
                    </p>
                  </div>
                </div>
              </div>
            )}

            {/* Citation Cards */}
            {results.results.length > 0 ? (
              <div className="space-y-4">
                {results.results.map((citation, index) => (
                  <DocumentCard
                    key={`${citation.document_id}-${index}`}
                    citation={citation}
                    onViewSource={onViewSource}
                  />
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <Search className="h-10 w-10 text-gray-300 mx-auto mb-3" />
                <p className="text-sm text-gray-500">
                  No relevant documents found for this case context.
                </p>
                <p className="text-xs text-gray-400 mt-1">
                  Try uploading relevant policy documents.
                </p>
              </div>
            )}
          </>
        )}

        {/* Initial State */}
        {!loading && !error && !results && (
          <div className="text-center py-8">
            <Sparkles className="h-10 w-10 text-gray-300 mx-auto mb-3" />
            <p className="text-sm text-gray-500">
              Enter case details to see relevant policies
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
