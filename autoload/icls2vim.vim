let s:plugin_root = fnamemodify(expand('<sfile>:p'), ':h:h')

function! icls2vim#convert(source) abort
  let l:source = a:source
  if empty(l:source)
    if &modified
      echoerr 'icls2vim: save the current buffer before converting it'
      return
    endif
    let l:source = expand('%:p')
  else
    let l:source = fnamemodify(expand(l:source), ':p')
  endif

  if empty(l:source)
    echoerr 'icls2vim: no source file; pass an .icls path or open a saved file'
    return
  endif

  if !filereadable(l:source)
    echoerr 'icls2vim: source file is missing or unreadable: ' . l:source
    return
  endif

  let l:python = get(g:, 'icls2vim_python', 'python3')
  if empty(exepath(l:python))
    echoerr 'icls2vim: Python 3 is required'
    return
  endif

  let l:colors_dir = get(
        \ g:,
        \ 'icls2vim_colors_dir',
        \ expand('~/.vim/colors'))
  let l:profiles = get(g:, 'icls2vim_profiles', [])
  if type(l:profiles) != v:t_list
    echoerr 'icls2vim: g:icls2vim_profiles must be a list'
    return
  endif
  let l:launcher = s:plugin_root . '/bin/icls2vim'
  let l:command = [
        \ l:python,
        \ l:launcher,
        \ l:source,
        \ ]
  for l:profile in l:profiles
    call extend(l:command, ['--profile', l:profile])
  endfor
  if get(g:, 'icls2vim_disable_italics', 0)
    call add(l:command, '--no-italics')
  endif
  call extend(l:command, [
        \ '--output-dir',
        \ l:colors_dir,
        \ '--no-report',
        \ ])
  let l:output = system(l:command)
  if v:shell_error
    echoerr 'icls2vim: conversion failed: ' . substitute(l:output, '\n', ' ', 'g')
    return
  endif

  echo substitute(l:output, '\n\+$', '', '')
endfunction
