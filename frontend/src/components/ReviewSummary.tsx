import React from 'react';
import { CheckCircle, AlertCircle, XCircle, TrendingUp, Code, FileText } from 'lucide-react';

interface ReviewSummaryProps {
  reviewData: any;
}

export const ReviewSummary: React.FC<ReviewSummaryProps> = ({ reviewData }) => {
  const detailedSummary = reviewData?.detailed_summary;
  
  if (!detailedSummary) {
    return <div className="text-gray-400">No detailed summary available</div>;
  }

  const executive = detailedSummary.executive_summary;
  const codeComparison = detailedSummary.code_comparison;
  const criticalIssues = detailedSummary.critical_issues_detail || [];
  const optimizations = detailedSummary.optimization_opportunities || [];
  const actionPlan = detailedSummary.action_plan;
  const metrics = detailedSummary.metrics_dashboard;

  return (
    <div className="space-y-6">
      {/* Executive Summary Card */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg p-6 text-white">
        <h2 className="text-2xl font-bold mb-4">📊 {executive.title}</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white/10 rounded p-3">
            <div className="text-3xl font-bold">{executive.overall_health_score}</div>
            <div className="text-sm">{executive.health_grade}</div>
          </div>
          <div className="bg-white/10 rounded p-3">
            <div className="text-3xl font-bold text-red-300">{executive.critical_count}</div>
            <div className="text-sm">Critical Issues</div>
          </div>
          <div className="bg-white/10 rounded p-3">
            <div className="text-3xl font-bold text-yellow-300">{executive.high_count}</div>
            <div className="text-sm">High Priority</div>
          </div>
          <div className="bg-white/10 rounded p-3">
            <div className="text-3xl font-bold text-green-300">{executive.optimizations_count}</div>
            <div className="text-sm">Optimizations</div>
          </div>
        </div>
      </div>

      {/* Code Comparison Section */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
          <Code className="w-6 h-6" />
          Code Comparison: Original vs Fixed
        </h3>
        
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
          {/* Original Code */}
          <div className="bg-gray-900 rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <h4 className="font-semibold text-red-400">❌ Original Code (With Issues)</h4>
              <span className="text-xs bg-red-900/50 px-2 py-1 rounded">
                {codeComparison.original_code.issues_highlighted.length} Issues
              </span>
            </div>
            <pre className="bg-gray-950 p-4 rounded overflow-x-auto text-sm">
              <code className="text-gray-200">{codeComparison.original_code.code}</code>
            </pre>
          </div>

          {/* Fixed Code */}
          <div className="bg-gray-900 rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <h4 className="font-semibold text-green-400">✅ Fixed Code (Issues Resolved)</h4>
              <span className="text-xs bg-green-900/50 px-2 py-1 rounded">
                {codeComparison.fixed_code.fixes_applied} Fixes Applied
              </span>
            </div>
            <pre className="bg-gray-950 p-4 rounded overflow-x-auto text-sm">
              <code className="text-gray-200">{codeComparison.fixed_code.code}</code>
            </pre>
          </div>
        </div>

        {/* Side-by-Side Fixes */}
        <div className="space-y-4">
          <h4 className="font-semibold text-lg">Detailed Fix Breakdown</h4>
          {codeComparison.side_by_side_fixes.map((fix: any, idx: number) => (
            <div key={idx} className="bg-gray-900 rounded-lg p-4 border-l-4 border-yellow-500">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <span className={`px-2 py-1 rounded text-xs font-semibold ${
                    fix.severity === 'critical' ? 'bg-red-600' :
                    fix.severity === 'high' ? 'bg-orange-600' :
                    'bg-yellow-600'
                  }`}>
                    {fix.severity.toUpperCase()}
                  </span>
                  <h5 className="font-semibold mt-2">Fix #{fix.issue_number}: {fix.issue_title}</h5>
                  <p className="text-sm text-gray-400">Line {fix.line_number}</p>
                </div>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
                <div>
                  <div className="text-xs text-red-400 font-semibold mb-1">❌ Buggy Code:</div>
                  <pre className="bg-red-900/20 p-2 rounded text-sm overflow-x-auto">
                    <code>{fix.buggy_code}</code>
                  </pre>
                </div>
                <div>
                  <div className="text-xs text-green-400 font-semibold mb-1">✅ Fixed Code:</div>
                  <pre className="bg-green-900/20 p-2 rounded text-sm overflow-x-auto">
                    <code>{fix.fixed_code}</code>
                  </pre>
                </div>
              </div>
              
              <div className="mt-3 p-3 bg-blue-900/20 rounded">
                <div className="text-sm"><strong>Explanation:</strong> {fix.explanation}</div>
                <div className="text-sm text-green-400 mt-1"><strong>Benefit:</strong> {fix.fix_benefit}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Critical Issues Detail */}
      {criticalIssues.length > 0 && (
        <div className="bg-red-900/20 rounded-lg p-6 border border-red-600">
          <h3 className="text-xl font-bold mb-4 flex items-center gap-2 text-red-400">
            <XCircle className="w-6 h-6" />
            Critical Issues Requiring Immediate Attention
          </h3>
          <div className="space-y-4">
            {criticalIssues.map((issue: any, idx: number) => (
              <div key={idx} className="bg-gray-900 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-3">
                  <span className="bg-red-600 px-3 py-1 rounded text-sm font-bold">{issue.issue_id}</span>
                  <h4 className="font-semibold">{issue.title}</h4>
                </div>
                <p className="text-gray-300 mb-3">{issue.description}</p>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
                  <div className="bg-red-900/30 p-3 rounded">
                    <div className="text-xs text-red-400 mb-1">Current Code:</div>
                    <code className="text-sm">{issue.current_code}</code>
                  </div>
                  <div className="bg-green-900/30 p-3 rounded">
                    <div className="text-xs text-green-400 mb-1">Fixed Code:</div>
                    <code className="text-sm">{issue.fixed_code}</code>
                  </div>
                </div>
                
                <div className="bg-gray-800 p-3 rounded">
                  <div className="text-sm font-semibold mb-2">Resolution Steps:</div>
                  <ol className="text-sm space-y-1">
                    {issue.resolution_steps.map((step: string, i: number) => (
                      <li key={i}>{step}</li>
                    ))}
                  </ol>
                  <div className="mt-2 flex gap-4 text-xs">
                    <span>⏱️ {issue.estimated_time}</span>
                    <span>💼 {issue.business_impact}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Optimization Opportunities */}
      {optimizations.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
            <TrendingUp className="w-6 h-6" />
            Optimization Opportunities
          </h3>
          <div className="grid grid-cols-1 gap-4">
            {optimizations.map((opt: any, idx: number) => (
              <div key={idx} className="bg-gray-900 rounded-lg p-4 border-l-4 border-blue-500">
                <div className="flex items-center justify-between mb-3">
                  <div>
                    <span className="bg-blue-600 px-2 py-1 rounded text-xs">{opt.optimization_id}</span>
                    <h4 className="font-semibold mt-2">{opt.title}</h4>
                    <p className="text-sm text-gray-400">{opt.category} • Priority: {opt.priority}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-green-400 font-semibold">{opt.expected_improvement}</div>
                    <div className="text-xs text-gray-400">Effort: {opt.implementation_effort}</div>
                  </div>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
                  <div>
                    <div className="text-xs text-orange-400 mb-1">Current Approach:</div>
                    <pre className="bg-orange-900/20 p-2 rounded text-sm overflow-x-auto">
                      <code>{opt.code_example.before}</code>
                    </pre>
                  </div>
                  <div>
                    <div className="text-xs text-green-400 mb-1">Improved Approach:</div>
                    <pre className="bg-green-900/20 p-2 rounded text-sm overflow-x-auto">
                      <code>{opt.code_example.after}</code>
                    </pre>
                  </div>
                </div>
                
                <div className="bg-blue-900/20 p-3 rounded">
                  <div className="text-sm"><strong>Benefits:</strong> {opt.benefits}</div>
                  <div className="text-sm mt-1"><strong>Explanation:</strong> {opt.code_example.explanation}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Action Plan */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
          <FileText className="w-6 h-6" />
          Prioritized Action Plan
        </h3>
        
        <div className="space-y-4">
          {actionPlan.immediate_actions.length > 0 && (
            <div>
              <h4 className="font-semibold text-red-400 mb-2">🔴 Immediate Actions (Do Now)</h4>
              <div className="space-y-2">
                {actionPlan.immediate_actions.map((action: any, idx: number) => (
                  <div key={idx} className="bg-red-900/20 p-3 rounded flex items-center justify-between">
                    <span>{action.action}</span>
                    <div className="flex gap-2 text-xs">
                      <span className="bg-red-700 px-2 py-1 rounded">{action.priority}</span>
                      <span className="bg-gray-700 px-2 py-1 rounded">Effort: {action.effort}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {actionPlan.short_term.length > 0 && (
            <div>
              <h4 className="font-semibold text-yellow-400 mb-2">🟡 Short Term (This Week)</h4>
              <div className="space-y-2">
                {actionPlan.short_term.map((action: any, idx: number) => (
                  <div key={idx} className="bg-yellow-900/20 p-3 rounded flex items-center justify-between">
                    <span>{action.action}</span>
                    <div className="flex gap-2 text-xs">
                      <span className="bg-yellow-700 px-2 py-1 rounded">{action.priority}</span>
                      <span className="bg-gray-700 px-2 py-1 rounded">Effort: {action.effort}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {actionPlan.long_term.length > 0 && (
            <div>
              <h4 className="font-semibold text-blue-400 mb-2">🔵 Long Term (Plan Ahead)</h4>
              <div className="space-y-2">
                {actionPlan.long_term.map((action: any, idx: number) => (
                  <div key={idx} className="bg-blue-900/20 p-3 rounded flex items-center justify-between">
                    <span>{action.action}</span>
                    <div className="flex gap-2 text-xs">
                      <span className="bg-blue-700 px-2 py-1 rounded">{action.priority}</span>
                      <span className="bg-gray-700 px-2 py-1 rounded">Effort: {action.effort}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Metrics Dashboard */}
      <div className="bg-gradient-to-r from-purple-900/50 to-blue-900/50 rounded-lg p-6">
        <h3 className="text-xl font-bold mb-4">📈 Code Quality Metrics</h3>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          <MetricCard title="Quality Index" value={`${metrics.code_quality_index}/100`} color="blue" />
          <MetricCard title="Maintainability" value={`${metrics.maintainability_index}/100`} color="green" />
          <MetricCard title="Technical Debt" value={`${metrics.technical_debt_hours}h`} color="orange" />
          <MetricCard title="Complexity" value={metrics.complexity_score} color="purple" />
          <MetricCard title="Test Coverage" value={metrics.test_coverage_needed} color="cyan" />
        </div>
      </div>
    </div>
  );
};

const MetricCard = ({ title, value, color }: { title: string; value: string; color: string }) => {
  const bgColors = {
    blue: 'bg-blue-900/30',
    green: 'bg-green-900/30',
    orange: 'bg-orange-900/30',
    purple: 'bg-purple-900/30',
    cyan: 'bg-cyan-900/30'
  };
  
  return (
    <div className={`${bgColors[color as keyof typeof bgColors]} rounded-lg p-4`}>
      <div className="text-sm text-gray-400">{title}</div>
      <div className="text-2xl font-bold mt-1">{value}</div>
    </div>
  );
};

export default ReviewSummary;