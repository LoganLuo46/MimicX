export default {
  testEnvironment: 'jsdom',
  transform: {
    '^.+\\.tsx?$': ['ts-jest', { useESM: true }]
  },
  extensionsToTreatAsEsm: ['.ts', '.tsx'],
  moduleNameMapper: {
    '\\.module\\.css$': 'identity-obj-proxy',
    '\\.(css|less|scss|sass)$': 'identity-obj-proxy',
    '\\.(jpg|jpeg|png|gif|eot|otf|webp|svg|ttf|woff|woff2|mp4|webm|wav|mp3|m4a|aac|oga)$': '<rootDir>/src/__mocks__/fileMock.js'
  },
  setupFilesAfterEnv: ['<rootDir>/src/setupTests.ts'],
  collectCoverage: true, // 开启覆盖率收集
  collectCoverageFrom: [
    'src/**/*.{js,jsx,ts,tsx}', // 统计这些文件
    '!**/node_modules/**'       // 排除 node_modules
  ],
  coverageDirectory: 'coverage', // 输出到 coverage 文件夹
  coverageReporters: ['text', 'lcov'] // 输出报告格式
};
