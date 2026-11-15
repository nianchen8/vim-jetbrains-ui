if exists('g:loaded_icls2vim')
  finish
endif
let g:loaded_icls2vim = 1

command! -nargs=? -complete=file ICls2Vim
      \ call icls2vim#convert(<q-args>)

if !exists('g:icls2vim_profiles')
  let g:icls2vim_profiles = []
  if get(g:, 'icls2vim_enable_cpp_modern', 0)
    call add(g:icls2vim_profiles, 'vim-cpp-modern')
  endif
  if get(g:, 'icls2vim_enable_python_enhanced', 0)
    call add(g:icls2vim_profiles, 'python-enhanced')
  endif
  if get(g:, 'icls2vim_enable_semantic_coc', 0)
    call add(g:icls2vim_profiles, 'semantic-coc')
  endif
endif
