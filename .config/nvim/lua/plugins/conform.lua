return {
	"stevearc/conform.nvim",
	event = "BufWritePre",
	config = function()
		require("conform").setup({
			formatters_by_ft = {
				lua = { "stylua" },
				python = { "autopep8" },
				javascript = { "prettier" },
				typescript = { "prettier" },
				c = { "clang-format" },
				cpp = { "clang-format" },
			},
			format_on_save = {
				timeout_ms = 2000,
				lsp_fallback = true,
			},
			formatters = {
				prettier = {
					inherit = true,
					prepend_args = { "--tab-width", "4", "--use-tabs", "true" },
				},
				stylua = {
					inherit = true,
					prepend_args = { "--indent-type", "Tabs", "--indent-width", "4" },
				},
				clang_format = {
					inherit = true,
					prepend_args = { "--style={UseTab: ForIndentation, TabWidth: 4, IndentWidth: 4}" },
				},
				autopep8 = {
					-- autopep8 no soporta tabs: fuerza 4 espacios por defecto (sin opción para tabs)
					inherit = true,
					prepend_args = { "--indent-size=4" },
				},
			},
		})
	end,
}
