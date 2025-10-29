import React, { useState } from 'react'
import { Upload, FileText, Bug, Zap, CheckCircle, AlertTriangle, XCircle, Code, Play } from 'lucide-react'
import axios from 'axios'

function App() {
  const [code, setCode] = useState('')
  const [language, setLanguage] = useState('python')
  const [file, setFile] = useState(null)
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('issues')

  const supportedLanguages = [
    { code: 'python', name: 'Python' },
    { code: 'javascript', name: 'JavaScript' },
    { code: 'typescript', name: 'TypeScript' },
    { code: 'java', name: 'Java' },
    { code: 'cpp', name: 'C++' },
    { code: 'c', name: 'C' },
    { code: 'go', name: 'Go' },
    { code: 'rust', name: 'Rust' },
    { code: 'ruby', name: 'Ruby' },
    { code: 'php', name: 'PHP' }
  ]

  const handleFileUpload = (event) => {
    const uploadedFile = event.target.files[0]
    if (uploadedFile) {
      setFile(uploadedFile)
      const reader = new FileReader()
      reader.onload = (e) => {
        setCode(e.target.result)
      }
      reader.readAsText(uploadedFile)
      
      // Auto-detect language from file extension
      const extension = uploadedFile.name.split('.').pop()
      const languageMap = {
        'py': 'python',
        'js': 'javascript',
        'ts': 'typescript',
        'java': 'java',
        'cpp': 'cpp',
        'c': 'c',
        'go': 'go',
        'rs': 'rust',
        'rb': 'ruby',
        'php': 'php'
      }
      if (languageMap[extension]) {
        setLanguage(languageMap[extension])
      }
    }
  }

  const handleReview = async () => {
    if (!code.trim()) {
      alert('Please enter some code or upload a file to review')
      return
    }

    setLoading(true)
    try {
      const response = await axios.post('http://127.0.0.1:8000/api/review', {
        code: code,
        language: language
      })
      setResults(response.data)
      setActiveTab('issues')
    } catch (error) {
      console.error('Review failed:', error)
      alert('Review failed. Please check if the backend server is running.')
    } finally {
      setLoading(false)
    }
  }

  const getSeverityIcon = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical':
      case 'high':
        return <XCircle className="w-5 h-5 text-red-500" />
      case 'medium':
        return <AlertTriangle className="w-5 h-5 text-yellow-500" />
      case 'low':
        return <CheckCircle className="w-5 h-5 text-blue-500" />
      default:
        return <CheckCircle className="w-5 h-5 text-gray-500" />
    }
  }

  const getSeverityColor = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical':
      case 'high':
        return 'border-red-200 bg-red-50'
      case 'medium':
        return 'border-yellow-200 bg-yellow-50'
      case 'low':
        return 'border-blue-200 bg-blue-50'
      default:
        return 'border-gray-200 bg-gray-50'
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center space-x-3">
            <Code className="w-8 h-8 text-blue-600" />
            <h1 className="text-2xl font-bold text-gray-900">AI-Powered Code Review System</h1>
          </div>
          <p className="text-gray-600 mt-1">Multi-agent code analysis using CrewAI and LangChain</p>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Section */}
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <FileText className="w-5 h-5 mr-2" />
                Code Input
              </h2>
              
              {/* File Upload */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Upload Code File
                </label>
                <div className="flex items-center space-x-4">
                  <label className="flex items-center px-4 py-2 bg-blue-50 text-blue-700 rounded-lg border border-blue-200 cursor-pointer hover:bg-blue-100">
                    <Upload className="w-4 h-4 mr-2" />
                    Choose File
                    <input
                      type="file"
                      className="hidden"
                      accept=".py,.js,.ts,.java,.cpp,.c,.go,.rs,.rb,.php"
                      onChange={handleFileUpload}
                    />
                  </label>
                  {file && (
                    <span className="text-sm text-gray-600">{file.name}</span>
                  )}
                </div>
              </div>

              {/* Language Selection */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Programming Language
                </label>
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                >
                  {supportedLanguages.map((lang) => (
                    <option key={lang.code} value={lang.code}>
                      {lang.name}
                    </option>
                  ))}
                </select>
              </div>

              {/* Code Textarea */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Code to Review
                </label>
                <textarea
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  placeholder="Paste your code here or upload a file..."
                  className="w-full h-64 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono text-sm"
                />
              </div>

              {/* Review Button */}
              <button
                onClick={handleReview}
                disabled={loading || !code.trim()}
                className="w-full flex items-center justify-center px-4 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium"
              >
                {loading ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Analyzing Code...
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4 mr-2" />
                    Run AI Review
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Results Section */}
          <div className="space-y-6">
            {results && (
              <div className="bg-white rounded-lg shadow-sm border">
                {/* Tab Navigation */}
                <div className="border-b border-gray-200">
                  <nav className="flex space-x-8 px-6">
                    <button
                      onClick={() => setActiveTab('issues')}
                      className={`py-4 px-1 border-b-2 font-medium text-sm ${
                        activeTab === 'issues'
                          ? 'border-red-500 text-red-600'
                          : 'border-transparent text-gray-500 hover:text-gray-700'
                      }`}
                    >
                      <Bug className="w-4 h-4 inline mr-2" />
                      Issues ({results.issues?.length || 0})
                    </button>
                    <button
                      onClick={() => setActiveTab('optimizations')}
                      className={`py-4 px-1 border-b-2 font-medium text-sm ${
                        activeTab === 'optimizations'
                          ? 'border-yellow-500 text-yellow-600'
                          : 'border-transparent text-gray-500 hover:text-gray-700'
                      }`}
                    >
                      <Zap className="w-4 h-4 inline mr-2" />
                      Optimizations ({results.optimizations?.length || 0})
                    </button>
                    <button
                      onClick={() => setActiveTab('summary')}
                      className={`py-4 px-1 border-b-2 font-medium text-sm ${
                        activeTab === 'summary'
                          ? 'border-green-500 text-green-600'
                          : 'border-transparent text-gray-500 hover:text-gray-700'
                      }`}
                    >
                      <CheckCircle className="w-4 h-4 inline mr-2" />
                      Summary
                    </button>
                  </nav>
                </div>

                {/* Tab Content */}
                <div className="p-6">
                  {activeTab === 'issues' && (
                    <div className="space-y-4">
                      <h3 className="text-lg font-semibold text-gray-900">Issues Found</h3>
                      {results.issues?.length > 0 ? (
                        results.issues.map((issue, index) => (
                          <div key={index} className={`p-4 rounded-lg border ${getSeverityColor(issue.severity)}`}>
                            <div className="flex items-start space-x-3">
                              {getSeverityIcon(issue.severity)}
                              <div className="flex-1">
                                <div className="flex items-center space-x-2 mb-1">
                                  <span className="font-medium text-gray-900">{issue.type}</span>
                                  <span className="text-xs px-2 py-1 bg-gray-100 text-gray-600 rounded">
                                    {issue.severity}
                                  </span>
                                  {issue.line && (
                                    <span className="text-xs px-2 py-1 bg-blue-100 text-blue-600 rounded">
                                      Line {issue.line}
                                    </span>
                                  )}
                                </div>
                                <p className="text-gray-700 mb-2">{issue.message}</p>
                                {issue.suggestion && (
                                  <p className="text-sm text-gray-600 bg-white p-2 rounded border-l-4 border-blue-400">
                                    <strong>Suggestion:</strong> {issue.suggestion}
                                  </p>
                                )}
                              </div>
                            </div>
                          </div>
                        ))
                      ) : (
                        <p className="text-gray-500 text-center py-8">No issues found! 🎉</p>
                      )}
                    </div>
                  )}

                  {activeTab === 'optimizations' && (
                    <div className="space-y-6">
                      <div className="flex items-center justify-between">
                        <h3 className="text-lg font-semibold text-gray-900">Optimization Opportunities</h3>
                        <span className="text-sm text-gray-500">
                          {results.optimizations?.length || 0} suggestions found
                        </span>
                      </div>
                      
                      {results.optimizations?.length > 0 ? (
                        results.optimizations.map((opt, index) => (
                          <div key={index} className="bg-white border border-gray-200 rounded-lg shadow-sm overflow-hidden">
                            {/* Header */}
                            <div className="bg-gradient-to-r from-yellow-50 to-orange-50 px-6 py-4 border-b border-gray-200">
                              <div className="flex items-start justify-between">
                                <div className="flex items-start space-x-3">
                                  <Zap className="w-6 h-6 text-yellow-600 mt-0.5" />
                                  <div>
                                    <h4 className="font-semibold text-gray-900 text-lg">
                                      {opt.title || opt.type || `Optimization ${index + 1}`}
                                    </h4>
                                    <div className="flex items-center space-x-4 mt-2">
                                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                                        opt.priority === 'high' ? 'bg-red-100 text-red-700' :
                                        opt.priority === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                                        'bg-green-100 text-green-700'
                                      }`}>
                                        {opt.priority || 'medium'} priority
                                      </span>
                                      {opt.effort && (
                                        <span className="px-2 py-1 text-xs font-medium rounded-full bg-blue-100 text-blue-700">
                                          {opt.effort} effort
                                        </span>
                                      )}
                                      <span className="px-2 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-700">
                                        {opt.type || 'optimization'}
                                      </span>
                                    </div>
                                  </div>
                                </div>
                              </div>
                            </div>

                            {/* Content */}
                            <div className="p-6 space-y-4">
                              {/* Description */}
                              <div>
                                <p className="text-gray-700 leading-relaxed">
                                  {opt.description || 'Optimization suggestion to improve code quality.'}
                                </p>
                              </div>

                              {/* Code Comparison */}
                              {(opt.current_code || opt.before) && (opt.improved_code || opt.after) && (
                                <div className="space-y-3">
                                  <h5 className="font-medium text-gray-900 flex items-center">
                                    <Code className="w-4 h-4 mr-2" />
                                    Code Comparison
                                  </h5>
                                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                                    <div className="bg-red-50 border border-red-200 rounded-lg overflow-hidden">
                                      <div className="bg-red-100 px-3 py-2 border-b border-red-200">
                                        <span className="text-xs font-medium text-red-700">❌ Current Code</span>
                                      </div>
                                      <pre className="p-3 text-sm text-red-800 font-mono overflow-x-auto whitespace-pre-wrap">
                                        {(opt.current_code || opt.before || '').split('\n').map((line, index) => (
                                          <div key={index} className="flex">
                                            <span className="text-red-400 select-none w-6 text-right mr-2 opacity-50 text-xs">
                                              {index + 1}
                                            </span>
                                            <span className="flex-1">{line}</span>
                                          </div>
                                        ))}
                                      </pre>
                                    </div>
                                    <div className="bg-green-50 border border-green-200 rounded-lg overflow-hidden">
                                      <div className="bg-green-100 px-3 py-2 border-b border-green-200">
                                        <span className="text-xs font-medium text-green-700">✅ Improved Code</span>
                                      </div>
                                      <pre className="p-3 text-sm text-green-800 font-mono overflow-x-auto whitespace-pre-wrap">
                                        {(opt.improved_code || opt.after || '').split('\n').map((line, index) => (
                                          <div key={index} className="flex">
                                            <span className="text-green-400 select-none w-6 text-right mr-2 opacity-50 text-xs">
                                              {index + 1}
                                            </span>
                                            <span className="flex-1">{line}</span>
                                          </div>
                                        ))}
                                      </pre>
                                    </div>
                                  </div>
                                </div>
                              )}

                              {/* Benefits & Implementation */}
                              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                                {opt.benefits && (
                                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                                    <h6 className="font-medium text-blue-900 mb-2">💡 Benefits</h6>
                                    <p className="text-sm text-blue-800">{opt.benefits}</p>
                                  </div>
                                )}
                                {opt.implementation_notes && (
                                  <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                                    <h6 className="font-medium text-purple-900 mb-2">🔧 Implementation</h6>
                                    <p className="text-sm text-purple-800">{opt.implementation_notes}</p>
                                  </div>
                                )}
                              </div>

                              {/* Technical Explanation */}
                              {opt.why_better && (
                                <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                                  <h6 className="font-medium text-gray-900 mb-2">🎯 Why This Is Better</h6>
                                  <p className="text-sm text-gray-700">{opt.why_better}</p>
                                </div>
                              )}
                            </div>
                          </div>
                        ))
                      ) : (
                        <div className="text-center py-12">
                          <Zap className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                          <p className="text-gray-500 text-lg">No optimization suggestions found</p>
                          <p className="text-gray-400 text-sm">Your code appears to be well-optimized!</p>
                        </div>
                      )}
                    </div>
                  )}

                  {activeTab === 'summary' && (
                    <div className="space-y-8">
                      <div className="flex items-center justify-between">
                        <h3 className="text-xl font-bold text-gray-900">Comprehensive Review Summary</h3>
                        <div className="text-sm text-gray-500">
                          Analysis completed • {new Date().toLocaleDateString()}
                        </div>
                      </div>

                      {/* Overview Stats */}
                      <div className="bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg p-6">
                        <h4 className="font-semibold text-gray-900 mb-4">📊 Analysis Overview</h4>
                        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                          <div className="text-center">
                            <div className="text-2xl font-bold text-red-600">
                              {results.summary?.total_issues_found || results.issues?.length || 0}
                            </div>
                            <div className="text-sm text-gray-600">Issues Found</div>
                          </div>
                          <div className="text-center">
                            <div className="text-2xl font-bold text-orange-600">
                              {results.summary?.critical_issues_count || 0}
                            </div>
                            <div className="text-sm text-gray-600">Critical Issues</div>
                          </div>
                          <div className="text-center">
                            <div className="text-2xl font-bold text-yellow-600">
                              {results.optimizations?.length || 0}
                            </div>
                            <div className="text-sm text-gray-600">Optimizations</div>
                          </div>
                          <div className="text-center">
                            <div className="text-2xl font-bold text-blue-600">
                              {results.summary?.quality_score || 'N/A'}/10
                            </div>
                            <div className="text-sm text-gray-600">Quality Score</div>
                          </div>
                        </div>
                      </div>

                      {/* Detailed Quality Metrics */}
                      <div>
                        <h4 className="font-semibold text-gray-900 mb-4">🎯 Quality Assessment</h4>
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                          {/* Quality Scores */}
                          <div className="space-y-4">
                            {[
                              { key: 'overall_quality', label: 'Overall Quality', score: 'quality_score', reasoning: 'quality_reasoning' },
                              { key: 'maintainability', label: 'Maintainability', score: 'maintainability_score', reasoning: 'maintainability_reasoning' },
                              { key: 'performance', label: 'Performance', score: 'performance_score', reasoning: 'performance_reasoning' },
                              { key: 'security', label: 'Security', score: 'security_score', reasoning: 'security_reasoning' }
                            ].map((metric) => {
                              const score = results.summary?.[metric.score] || 0
                              const getScoreColor = (score) => {
                                if (score >= 8) return 'text-green-600 bg-green-50 border-green-200'
                                if (score >= 6) return 'text-yellow-600 bg-yellow-50 border-yellow-200'
                                if (score >= 4) return 'text-orange-600 bg-orange-50 border-orange-200'
                                return 'text-red-600 bg-red-50 border-red-200'
                              }
                              
                              return (
                                <div key={metric.key} className={`border rounded-lg p-4 ${getScoreColor(score)}`}>
                                  <div className="flex items-center justify-between mb-2">
                                    <span className="font-medium">{metric.label}</span>
                                    <span className="font-bold text-lg">{score}/10</span>
                                  </div>
                                  <div className="text-sm capitalize mb-1">
                                    Status: {results.summary?.[metric.key] || 'Unknown'}
                                  </div>
                                  {results.summary?.[metric.reasoning] && (
                                    <div className="text-sm opacity-90">
                                      {results.summary[metric.reasoning]}
                                    </div>
                                  )}
                                </div>
                              )
                            })}
                          </div>

                          {/* Code Analysis */}
                          <div className="space-y-4">
                            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                              <h5 className="font-medium text-gray-900 mb-3">📈 Code Metrics</h5>
                              <div className="space-y-2 text-sm">
                                <div className="flex justify-between">
                                  <span>Complexity:</span>
                                  <span className="font-medium capitalize">
                                    {results.summary?.code_complexity || 'Medium'}
                                  </span>
                                </div>
                                <div className="flex justify-between">
                                  <span>Technical Debt:</span>
                                  <span className="font-medium capitalize">
                                    {results.summary?.technical_debt || 'Medium'}
                                  </span>
                                </div>
                                <div className="flex justify-between">
                                  <span>Refactoring Needed:</span>
                                  <span className="font-medium capitalize">
                                    {results.summary?.refactoring_needed || 'Partial'}
                                  </span>
                                </div>
                              </div>
                            </div>

                            {/* Strengths and Weaknesses */}
                            {(results.summary?.strengths?.length > 0 || results.summary?.weaknesses?.length > 0) && (
                              <div className="space-y-3">
                                {results.summary?.strengths?.length > 0 && (
                                  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                                    <h6 className="font-medium text-green-900 mb-2">✅ Strengths</h6>
                                    <ul className="text-sm text-green-800 space-y-1">
                                      {results.summary.strengths.slice(0, 3).map((strength, idx) => (
                                        <li key={idx}>• {strength}</li>
                                      ))}
                                    </ul>
                                  </div>
                                )}
                                {results.summary?.weaknesses?.length > 0 && (
                                  <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                                    <h6 className="font-medium text-red-900 mb-2">⚠️ Areas for Improvement</h6>
                                    <ul className="text-sm text-red-800 space-y-1">
                                      {results.summary.weaknesses.slice(0, 3).map((weakness, idx) => (
                                        <li key={idx}>• {weakness}</li>
                                      ))}
                                    </ul>
                                  </div>
                                )}
                              </div>
                            )}
                          </div>
                        </div>
                      </div>

                      {/* Complete Fixed Code Section */}
                      {results.metadata?.complete_fixed_code && results.metadata?.original_code && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-4">📝 Complete Code Analysis</h4>
                          <div className="bg-white border border-gray-200 rounded-lg overflow-hidden">
                            <div className="grid grid-cols-1 lg:grid-cols-2 gap-0">
                              {/* Original Code */}
                              <div className="bg-red-50 border-r border-gray-200">
                                <div className="bg-red-100 px-4 py-3 border-b border-red-200">
                                  <div className="flex items-center space-x-2">
                                    <XCircle className="w-5 h-5 text-red-600" />
                                    <h5 className="font-medium text-red-900">Your Original Code</h5>
                                    <span className="text-xs bg-red-200 text-red-700 px-2 py-1 rounded">
                                      {results.issues?.length || 0} issues found
                                    </span>
                                  </div>
                                </div>
                                <div className="p-4 max-h-96 overflow-y-auto">
                                  <pre className="text-sm text-red-800 font-mono whitespace-pre-wrap">
                                    {results.metadata.original_code.split('\n').map((line, index) => (
                                      <div key={index} className="flex">
                                        <span className="text-red-500 select-none w-8 text-right mr-3 opacity-60">
                                          {index + 1}
                                        </span>
                                        <span className="flex-1">{line}</span>
                                      </div>
                                    ))}
                                  </pre>
                                </div>
                              </div>

                              {/* Fixed Code */}
                              <div className="bg-green-50">
                                <div className="bg-green-100 px-4 py-3 border-b border-green-200">
                                  <div className="flex items-center space-x-2">
                                    <CheckCircle className="w-5 h-5 text-green-600" />
                                    <h5 className="font-medium text-green-900">Complete Fixed Code</h5>
                                    <span className="text-xs bg-green-200 text-green-700 px-2 py-1 rounded">
                                      All issues resolved
                                    </span>
                                  </div>
                                </div>
                                <div className="p-4 max-h-96 overflow-y-auto">
                                  <pre className="text-sm text-green-800 font-mono whitespace-pre-wrap">
                                    {results.metadata.complete_fixed_code.split('\n').map((line, index) => (
                                      <div key={index} className="flex">
                                        <span className="text-green-500 select-none w-8 text-right mr-3 opacity-60">
                                          {index + 1}
                                        </span>
                                        <span className="flex-1">{line}</span>
                                      </div>
                                    ))}
                                  </pre>
                                </div>
                              </div>
                            </div>
                            
                            {/* Copy Button */}
                            <div className="bg-gray-50 px-4 py-3 border-t border-gray-200">
                              <button
                                onClick={() => {
                                  navigator.clipboard.writeText(results.metadata.complete_fixed_code)
                                  alert('Fixed code copied to clipboard!')
                                }}
                                className="flex items-center space-x-2 px-3 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 text-sm font-medium"
                              >
                                <Code className="w-4 h-4" />
                                <span>Copy Fixed Code</span>
                              </button>
                            </div>
                          </div>
                        </div>
                      )}

                      {/* Individual Code Fixes Section */}
                      {results.issues?.length > 0 && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-4">🔧 Individual Issue Fixes</h4>
                          <div className="space-y-4">
                            {results.issues.slice(0, 5).map((issue, index) => (
                              <div key={index} className="bg-white border border-gray-200 rounded-lg p-4">
                                <div className="flex items-start space-x-3">
                                  {getSeverityIcon(issue.severity)}
                                  <div className="flex-1">
                                    <div className="flex items-center space-x-2 mb-2">
                                      <span className="font-medium text-gray-900">{issue.message}</span>
                                      <span className={`text-xs px-2 py-1 rounded ${
                                        issue.severity === 'critical' ? 'bg-red-100 text-red-700' :
                                        issue.severity === 'high' ? 'bg-orange-100 text-orange-700' :
                                        'bg-yellow-100 text-yellow-700'
                                      }`}>
                                        {issue.severity}
                                      </span>
                                    </div>
                                    
                                    {issue.current_code && issue.fixed_code && (
                                      <div className="grid grid-cols-1 lg:grid-cols-2 gap-3 mt-3">
                                        <div className="bg-red-50 border border-red-200 rounded p-3">
                                          <div className="text-xs font-medium text-red-700 mb-1">
                                            ❌ Buggy Code {issue.line && `(Line ${issue.line})`}:
                                          </div>
                                          <pre className="text-sm text-red-800 font-mono">{issue.current_code}</pre>
                                        </div>
                                        <div className="bg-green-50 border border-green-200 rounded p-3">
                                          <div className="text-xs font-medium text-green-700 mb-1">✅ Fixed Code:</div>
                                          <pre className="text-sm text-green-800 font-mono">{issue.fixed_code}</pre>
                                        </div>
                                      </div>
                                    )}
                                    
                                    {issue.explanation && (
                                      <div className="mt-3 p-3 bg-blue-50 border border-blue-200 rounded">
                                        <div className="text-xs font-medium text-blue-700 mb-1">💡 Explanation:</div>
                                        <p className="text-sm text-blue-800">{issue.explanation}</p>
                                      </div>
                                    )}
                                  </div>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Action Plan */}
                      <div>
                        <h4 className="font-semibold text-gray-900 mb-4">🎯 Recommended Action Plan</h4>
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                          {/* Priority Actions */}
                          {results.summary?.priority_actions?.length > 0 && (
                            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                              <h5 className="font-medium text-red-900 mb-3">🚨 Immediate Actions</h5>
                              <ul className="space-y-2">
                                {results.summary.priority_actions.map((action, index) => (
                                  <li key={index} className="flex items-start space-x-2">
                                    <AlertTriangle className="w-4 h-4 text-red-600 mt-0.5 flex-shrink-0" />
                                    <span className="text-sm text-red-800">{action}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {/* General Recommendations */}
                          {results.summary?.recommendations?.length > 0 && (
                            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                              <h5 className="font-medium text-blue-900 mb-3">💡 General Recommendations</h5>
                              <ul className="space-y-2">
                                {results.summary.recommendations.map((rec, index) => (
                                  <li key={index} className="flex items-start space-x-2">
                                    <CheckCircle className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                                    <span className="text-sm text-blue-800">{rec}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      </div>

                      {/* Refactoring Suggestions */}
                      {results.summary?.refactoring_suggestions?.length > 0 && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-4">🔄 Refactoring Opportunities</h4>
                          <div className="space-y-4">
                            {results.summary.refactoring_suggestions.map((suggestion, index) => (
                              <div key={index} className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                                <h5 className="font-medium text-purple-900 mb-2">{suggestion.area}</h5>
                                <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
                                  <div>
                                    <div className="text-xs font-medium text-purple-700 mb-1">Current Approach:</div>
                                    <p className="text-sm text-purple-800">{suggestion.current_approach}</p>
                                  </div>
                                  <div>
                                    <div className="text-xs font-medium text-purple-700 mb-1">Suggested Approach:</div>
                                    <p className="text-sm text-purple-800">{suggestion.suggested_approach}</p>
                                  </div>
                                </div>
                                <div className="mt-2 text-xs text-purple-700">
                                  <strong>Benefits:</strong> {suggestion.benefits}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            )}

            {!results && (
              <div className="bg-white rounded-lg shadow-sm border p-8 text-center">
                <Code className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">Ready for AI Review</h3>
                <p className="text-gray-600">
                  Upload a code file or paste code in the editor, then click "Run AI Review" to get comprehensive analysis from our multi-agent system.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
