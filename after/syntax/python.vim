if index(get(g:, 'icls2vim_profiles', []), 'python-syntax') < 0
  finish
endif

" Restore modern Vim syntax that predates the upstream python-syntax plugin.
syntax match pythonConditional "^\s*\zscase\%(\s\+.*:.*$\)\@="
syntax match pythonConditional "^\s*\zsmatch\%(\s\+.*:\s*\%(#.*\)\=$\)\@="
syntax match pythonInclude "^\s*\zslazy\ze\s\+\%(from\|import\)\>"
syntax match pythonStatement "\<type\ze\s\+\h\w*" nextgroup=pythonType skipwhite
syntax match pythonType "\h\w*" display contained
