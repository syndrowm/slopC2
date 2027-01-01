ENTRY(pic_entry)
SECTIONS {
  . = 0;
  .text : { KEEP(*(.text.pic_entry)) *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) }
  /DISCARD/ : { *(.eh_frame*) *(.comment*) *(.note*) }
}
