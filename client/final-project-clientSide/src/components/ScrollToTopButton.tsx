import { Box, Fab } from '@mui/material';
import KeyboardDoubleArrowUpIcon from '@mui/icons-material/KeyboardDoubleArrowUp';
import { useState, useEffect } from 'react';

export default function ScrollToTopButton() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const onScroll = () => setVisible(window.scrollY > 50);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  if (!visible) return null;

  return (
    <Box
      sx={{
        position: 'fixed',
        bottom: 32,
        right: 24,
        zIndex: 1300,
        animation: 'floatUpDown 2s ease-in-out infinite',
        '@keyframes floatUpDown': {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-6px)' },
        },
      }}
    >
      <Fab
        size="medium"
        color="primary"
        onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
        aria-label="scroll to top"
      >
        <KeyboardDoubleArrowUpIcon />
      </Fab>
    </Box>
  );
}
