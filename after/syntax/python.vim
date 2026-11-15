if index(get(g:, 'icls2vim_profiles', []), 'python-enhanced') < 0
  finish
endif

" Split Vim's single pythonBuiltin group without replacing its maintained syntax.
syntax clear pythonBuiltin
syntax clear pythonConstant

syntax match pythonBuiltinType '\v(^|[^\w.])\zs%(object|bool|int|float|complex|tuple|str|list|dict|set|frozenset|bytearray|bytes)\ze([^\w]|$)'
syntax match pythonBuiltinFunc '\v(^|[^\w.])\zs%(abs|aiter|all|anext|any|ascii|bin|breakpoint|callable|chr|classmethod|compile|delattr|dir|divmod|enumerate|eval|exec|filter|format|getattr|globals|hasattr|hash|help|hex|id|input|isinstance|issubclass|iter|len|locals|map|max|memoryview|min|next|oct|open|ord|pow|print|property|range|repr|reversed|round|setattr|slice|sorted|staticmethod|sum|super|vars|zip|__import__)\ze([^\w]|$)'
syntax match pythonBuiltinFunc '\v(^|[^\w.])\zstype\ze\('
syntax match pythonBuiltinObj '\v(^|[^\w.])\zs%(quit|exit|copyright|credits|license)\ze([^\w]|$)'
syntax keyword pythonConstant NotImplemented Ellipsis __debug__
syntax keyword pythonNone None

" Syntax files load after a startup colorscheme and may force their defaults.
highlight! link pythonBoolean Statement
highlight! link pythonBuiltinType Type
highlight! link pythonBuiltinFunc IclsFunctionCall
highlight! link pythonBuiltinObj Identifier
highlight! link pythonEllipsis Operator
highlight! link pythonExceptions Type
highlight! link pythonNone Statement
