if exists('g:loaded_icls2vim')
  finish
endif
let g:loaded_icls2vim = 1

command! -nargs=? -complete=file ICls2Vim
      \ call icls2vim#convert(<q-args>)
command! -nargs=1 ICls2VimProfileEnable
      \ call icls2vim#integration#enable(<q-args>)
command! -nargs=1 ICls2VimProfileDisable
      \ call icls2vim#integration#disable(<q-args>)
command! -nargs=0 ICls2VimIntegrationStatus
      \ echo icls2vim#integration#status()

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

augroup ICls2VimIntegrations
  autocmd!
  autocmd ColorScheme * call icls2vim#integration#sync_if_needed()
augroup END

call icls2vim#integration#sync_if_needed()
